#!/usr/bin/env python3
"""Install the dedicated MIDAS Actions runner; never dispatch or replay a job.

Python standard library only. Run locally on the owner's Apple Silicon Mac.
Registration credentials are captured in memory and never included in output.
"""
from __future__ import annotations

import argparse
import base64
import contextlib
import fcntl
import hashlib
import json
import os
import platform
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.request
import uuid
from pathlib import Path

REPO = "idealab2026/laboratorio-cuantitativo"
OWNER = "idealab2026"
REPO_URL = "https://github.com/" + REPO
API = "repos/" + REPO
VARIABLE = "MIDAS_EXECUTION_RUNNER"
APPROVAL_ENDPOINT = API + "/actions/permissions/fork-pr-contributor-approval"
APPROVAL_POLICY = "all_external_contributors"
LABELS = {"self-hosted", "macos", "midas"}
ACTIVE_STATUSES = ("queued", "in_progress", "waiting", "pending", "requested")
UNSTARTED_STATUSES = frozenset({"queued", "waiting", "pending", "requested"})
WORKFLOWS = (
    "operational-clock.yml", "preopen-clock-backup.yml", "operational-status.yml",
    "market_data_xnys.yml", "recover_held_marks.yml", "classic_sp500.yml",
    "classic_passive_recovery.yml", "buy_the_dip_strategy.yml", "capital_cycle.yml",
    "weekly_ml_daily.yml", "weekly_ml.yml", "timesfm_daily.yml", "timesfm_one_day.yml",
    "timesfm_weekly.yml", "tfg_ahp.yml", "tfg_ahp_forward_daily.yml", "gs_quant_paper.yml",
    "multi_agent_paper.yml", "genetic_sp500.yml",
)
ROUTING = (
    "${{ fromJSON(github.repository == 'idealab2026/laboratorio-cuantitativo' && "
    "github.ref == 'refs/heads/main' && github.event_name != 'pull_request' && "
    "github.event_name != 'pull_request_target' && vars.MIDAS_EXECUTION_RUNNER == 'mac' "
    "&& '[\"self-hosted\",\"macOS\",\"midas\"]' || '[\"ubuntu-latest\"]') }}"
)
TOKEN_ENV = ("GH_TOKEN", "GITHUB_TOKEN", "GH_ENTERPRISE_TOKEN", "GITHUB_ENTERPRISE_TOKEN",
             "ACTIONS_RUNNER_INPUT_TOKEN")
MARKER = ".midas-install.json"


class RunnerError(Exception):
    """An operator-facing message that contains no subprocess output or secrets."""


def runner_directory() -> Path:
    return Path.home() / "Library" / "Application Support" / "IdeaLabMIDAS" / "actions-runner"


def build_plan(mode: str = "install", install_deps: bool = False,
               cancel_unstarted: bool = False) -> dict:
    """Pure preview: no subprocess, network, token lookup or filesystem mutation."""
    return {
        "mode": mode, "repository": REPO, "directory": str(runner_directory()),
        "required_host": "Darwin arm64", "labels": ["self-hosted", "macOS", "midas"],
        "identity": OWNER, "install_homebrew": False,
        "optional_homebrew_packages": ["jq", "libomp"] if install_deps else [],
        "selector": {"name": VARIABLE, "value": "hosted" if mode == "hosted" else "mac"},
        "activation_gates": ["institutional gh identity", "verified official SHA256",
                             "external contributions require approval", "no active external runs",
                             "dedicated runner online and idle", "routing merged into main",
                             "no nonterminal affected runs", "main unchanged before activation"],
        "dispatch_jobs": False, "cancel_jobs": cancel_unstarted, "replay_jobs": False,
        "cancellation_scope": "unstarted trusted main affected runs only" if cancel_unstarted else None,
        "execution_proven": False,
    }


def clean_environment(source: dict | None = None) -> dict:
    env = dict(os.environ if source is None else source)
    present = [key for key in TOKEN_ENV if env.get(key)]
    if present:
        raise RunnerError("Retire del entorno los tokens " + ", ".join(present) +
                          "; se requiere la sesión institucional guardada de gh.")
    if env.get("GH_HOST", "github.com") != "github.com":
        raise RunnerError("GH_HOST debe ser github.com.")
    # Never inherit gh wire tracing, shell tracing, or a repository override.
    for key in ("GH_DEBUG", "GH_REPO", "BASH_ENV", "ENV", "SHELLOPTS", "BASHOPTS"):
        env.pop(key, None)
    env.update(GH_HOST="github.com", GH_PROMPT_DISABLED="1", GH_PAGER="cat")
    env["PATH"] = "/opt/homebrew/bin:/opt/homebrew/sbin:" + env.get("PATH", "/usr/bin:/bin")
    return env


def require_mac(system: str | None = None, machine: str | None = None) -> None:
    if (system or platform.system()) != "Darwin" or (machine or platform.machine()) != "arm64":
        raise RunnerError("La instalación requiere macOS ARM64 nativo (Apple Silicon), sin Rosetta.")
    if hasattr(os, "geteuid") and os.geteuid() == 0:
        raise RunnerError("Ejecute como el usuario de la sesión del Mac, sin sudo.")


def command(args: list[str], env: dict, label: str, *, cwd: Path | None = None,
            timeout: int = 60) -> str:
    """No shell; never forward raw argv, stdout/stderr, or exception text on failure."""
    try:
        result = subprocess.run(args, cwd=cwd, env=env, text=True, capture_output=True,
                                check=False, timeout=timeout)
    except (OSError, subprocess.SubprocessError):
        raise RunnerError(label + ": ejecución no confirmada; consulte --status antes de repetir.") from None
    if result.returncode:
        raise RunnerError(label + ": falló (código " + str(result.returncode) +
                          "). No se muestra salida que pudiera contener credenciales.")
    return result.stdout


class GitHub:
    def __init__(self, env: dict, credential: str | None = None):
        self.env = env
        self.auth_env = dict(env)
        if credential:
            self.auth_env["GH_TOKEN"] = credential

    def api(self, endpoint: str, *, method: str = "GET", fields: dict | None = None,
            timeout: float = 60) -> dict:
        args = ["gh", "api", "--hostname", "github.com", "--method", method,
                "-H", "Accept: application/vnd.github+json", endpoint]
        for key, value in (fields or {}).items():
            args.extend(["--raw-field", key + "=" + value])
        raw = command(args, self.auth_env, "Consulta GitHub" if method == "GET" else "Cambio GitHub",
                      timeout=timeout)
        if not raw.strip() and method != "GET":
            return {}
        try:
            data = json.loads(raw)
        except (ValueError, TypeError):
            raise RunnerError("GitHub devolvió una respuesta JSON inválida.") from None
        if not isinstance(data, dict):
            raise RunnerError("GitHub devolvió un objeto inesperado.")
        return data

    def identity(self) -> None:
        if self.api("user").get("login") != OWNER:
            raise RunnerError("La credencial local seleccionada no identifica a idealab2026. "
                              "Autentique esa cuenta en gh; no se cambia la cuenta global.")

    def collection(self, endpoint: str, key: str) -> list[dict]:
        result = []
        separator = "&" if "?" in endpoint else "?"
        for page in range(1, 101):
            data = self.api(endpoint + separator + "per_page=100&page=" + str(page))
            count, rows = data.get("total_count"), data.get(key)
            if type(count) is not int or count < 0 or not isinstance(rows, list):
                raise RunnerError("Inventario GitHub incompleto; no se cambia el selector.")
            if any(not isinstance(row, dict) for row in rows):
                raise RunnerError("Inventario GitHub inválido.")
            result.extend(rows)
            if len(result) >= count:
                return result
            if not rows:
                break
        raise RunnerError("No se pudo leer el inventario completo; no se cambia el selector.")

    def runners(self) -> list[dict]:
        return self.collection(API + "/actions/runners", "runners")

    def selector(self) -> str | None:
        for item in self.collection(API + "/actions/variables", "variables"):
            if item.get("name") == VARIABLE:
                value = item.get("value")
                if not isinstance(value, str):
                    raise RunnerError("Selector remoto inválido.")
                return value
        return None

    def set_selector(self, value: str) -> None:
        if value not in ("mac", "hosted"):
            raise RunnerError("Selector no permitido.")
        command(["gh", "variable", "set", VARIABLE, "--body", value, "--repo", REPO],
                self.auth_env, "Cambio del selector " + VARIABLE)
        if self.selector() != value:
            raise RunnerError("Cambio del selector no confirmado. Consulte --status; no relance jobs.")

    def main_sha(self) -> str:
        value = self.api(API + "/git/ref/heads/main").get("object", {}).get("sha")
        if not isinstance(value, str) or not re.fullmatch(r"[0-9a-f]{40}", value):
            raise RunnerError("No se pudo fijar el commit actual de main.")
        return value


def institutional_github(env: dict) -> GitHub:
    # Select the stored account per process; preserve other projects' global gh account.
    token = command(["gh", "auth", "token", "--hostname", "github.com", "--user", OWNER],
                    env, "Acceso a la credencial institucional guardada").strip()
    if not token or any(char.isspace() for char in token):
        raise RunnerError("No hay una credencial institucional local válida en gh.")
    gh = GitHub(env, token)
    token = None
    gh.identity()
    return gh


def require_external_approval(gh: GitHub, *, allow_change: bool = True) -> str:
    current = gh.api(APPROVAL_ENDPOINT).get("approval_policy")
    if current != APPROVAL_POLICY and allow_change:
        gh.api(APPROVAL_ENDPOINT, method="PUT", fields={"approval_policy": APPROVAL_POLICY})
        current = gh.api(APPROVAL_ENDPOINT).get("approval_policy")
    if current != APPROVAL_POLICY:
        raise RunnerError("No se confirmó aprobación obligatoria para todos los colaboradores "
                          "externos; el runner no se registra, arranca ni activa.")
    return current


def verify_routing_text(text: str, workflow: str) -> None:
    routes = re.findall(r"^\s*runs-on:\s*(.*?)\s*$", text, re.MULTILINE)
    if not routes or any(route != ROUTING for route in routes):
        raise RunnerError("main aún no contiene el enrutado aprobado: " + workflow)


def verify_main_routing(gh: GitHub) -> str:
    sha = gh.main_sha()
    for filename in WORKFLOWS:
        data = gh.api(API + "/contents/.github/workflows/" + filename + "?ref=" + sha)
        try:
            if data.get("encoding") != "base64":
                raise ValueError()
            content = base64.b64decode(data["content"]).decode("utf-8")
        except (KeyError, ValueError, UnicodeError, TypeError):
            raise RunnerError("No se pudo verificar el workflow " + filename) from None
        verify_routing_text(content, filename)
    return sha


def active_runs(gh: GitHub) -> list[dict]:
    found = {}
    for status in ACTIVE_STATUSES:
        rows = gh.collection(API + "/actions/runs?status=" + status, "workflow_runs")
        for run in rows:
            path = run.get("path")
            if not isinstance(path, str) or type(run.get("id")) is not int:
                raise RunnerError("Inventario de ejecuciones inválido; cambio bloqueado.")
            if run.get("status") != "completed":
                found[run["id"]] = run
    return [found[key] for key in sorted(found)]


def blocking_runs(gh: GitHub) -> list[dict]:
    paths = {".github/workflows/" + name for name in WORKFLOWS}
    return [{"id": run["id"], "workflow": run["path"], "status": run.get("status"),
             "url": REPO_URL + "/actions/runs/" + str(run["id"])}
            for run in active_runs(gh) if run["path"].split("@", 1)[0] in paths]


def require_no_external_runs(gh: GitHub) -> None:
    blocked = []
    for run in active_runs(gh):
        origin = run.get("head_repository")
        if not isinstance(origin, dict) or origin.get("full_name") != REPO:
            blocked.append(str(run["id"]))
    if blocked:
        raise RunnerError("Antes de arrancar el runner deben resolverse las ejecuciones externas "
                          "o de origen no verificable: " + ", ".join(blocked) +
                          ". La política nueva no revoca aprobaciones antiguas; no se cancelan automáticamente.")


def require_quiet(gh: GitHub) -> None:
    active = blocking_runs(gh)
    if active:
        details = "; ".join(str(run["id"]) + " " + str(run["status"]) + " " + run["url"]
                            for run in active)
        raise RunnerError("Cambio bloqueado por ejecuciones no terminales: " + details +
                          ". Los trabajos en cola no se trasladan al Mac; no se cancelan ni relanzan.")


def cancellation_identity(run: dict, run_id: int) -> tuple:
    """Reject unknown origin, PR events, another attempt, and any observed start."""
    path = run.get("path")
    paths = {".github/workflows/" + name for name in WORKFLOWS}
    if (run.get("id") != run_id or not isinstance(path, str) or
            path.split("@", 1)[0] not in paths or run.get("head_branch") != "main" or
            run.get("event") not in ("push", "schedule", "workflow_dispatch", "workflow_run") or
            not isinstance(run.get("repository"), dict) or
            run["repository"].get("full_name") != REPO or
            not isinstance(run.get("head_repository"), dict) or
            run["head_repository"].get("full_name") != REPO or
            run.get("status") not in UNSTARTED_STATUSES or
            type(run.get("run_attempt")) is not int or run["run_attempt"] < 1 or
            not isinstance(run.get("head_sha"), str) or
            not re.fullmatch(r"[0-9a-f]{40}", run["head_sha"])):
        raise RunnerError("No se puede cancelar de forma acreditada el run " + str(run_id) +
                          ": origen, referencia, intento o estado no permitido. No se toca.")
    return run_id, run["head_sha"], run["run_attempt"], path


def verify_unstarted_jobs(gh: GitHub, run_id: int, attempt: int) -> None:
    jobs = gh.collection(API + "/actions/runs/" + str(run_id) + "/attempts/" +
                         str(attempt) + "/jobs", "jobs")
    for job in jobs:
        steps = job.get("steps")
        if (job.get("run_id") != run_id or job.get("status") != "queued" or
                "started_at" not in job or job["started_at"] is not None or
                job.get("completed_at") is not None or job.get("conclusion") is not None or
                not isinstance(steps, list) or
                any(not isinstance(step, dict) or step.get("status") != "queued" or
                    step.get("started_at") is not None or step.get("completed_at") is not None or
                    step.get("conclusion") is not None for step in steps)):
            raise RunnerError("El run " + str(run_id) +
                              " tiene un job iniciado o no verificable; no se cancela.")


def cancel_idle_runs(gh: GitHub, report: dict) -> None:
    """Opt-in cancellation only, with fresh run/job checks and terminal receipts.

    GitHub has no atomic conditional-cancel endpoint. A start between the final
    GET and POST remains possible; no observed running job is ever cancelled.
    """
    paths = {".github/workflows/" + name for name in WORKFLOWS}
    candidates = [run for run in active_runs(gh) if run["path"].split("@", 1)[0] in paths]
    reviewed = []
    # Review every candidate before cancelling any, so an already running peer
    # or unverified origin blocks the whole transition without partial mutation.
    for candidate in candidates:
        run_id = candidate["id"]
        current = gh.api(API + "/actions/runs/" + str(run_id))
        if current.get("status") == "completed":
            continue
        identity = cancellation_identity(current, run_id)
        verify_unstarted_jobs(gh, run_id, identity[2])
        reviewed.append(identity)
    for identity in reviewed:
        run_id = identity[0]
        endpoint = API + "/actions/runs/" + str(run_id)
        current = gh.api(endpoint)
        if current.get("status") == "completed":
            continue
        if cancellation_identity(current, run_id) != identity:
            raise RunnerError("El intento del run " + str(run_id) + " cambió; no se cancela.")
        verify_unstarted_jobs(gh, run_id, identity[2])
        # This is deliberately the last network read before the cancellation.
        if cancellation_identity(gh.api(endpoint), run_id) != identity:
            raise RunnerError("El run " + str(run_id) + " cambió durante la comprobación.")
        report["cancel_requested_ids"].append(run_id)
        gh.api(endpoint + "/cancel", method="POST")
    deadline = time.monotonic() + 45
    pending = set(report["cancel_requested_ids"]) - set(report["cancelled_ids"])
    while pending:
        for run_id in sorted(pending):
            remaining = deadline - time.monotonic()
            if remaining <= 0:
                raise RunnerError("Cancelación no confirmada en 45 segundos: " +
                                  ", ".join(map(str, sorted(pending))) + ". Selector sin cambiar.")
            current = gh.api(API + "/actions/runs/" + str(run_id), timeout=min(10, remaining))
            if current.get("status") == "completed":
                if current.get("conclusion") != "cancelled":
                    raise RunnerError("El run " + str(run_id) +
                                      " terminó con otro resultado; revise su ejecución antes de activar.")
                report["cancelled_ids"].append(run_id)
                pending.remove(run_id)
        if pending:
            time.sleep(max(0, min(2, deadline - time.monotonic())))


def release_asset(release: dict) -> dict:
    tag = release.get("tag_name", "")
    if release.get("draft") or release.get("prerelease") or not re.fullmatch(r"v[0-9]+\.[0-9]+\.[0-9]+", tag):
        raise RunnerError("La versión oficial del runner no es una release estable válida.")
    name = "actions-runner-osx-arm64-" + tag[1:] + ".tar.gz"
    assets = [item for item in release.get("assets", []) if item.get("name") == name]
    if len(assets) != 1:
        raise RunnerError("No hay un único paquete oficial osx-arm64.")
    asset = assets[0]
    expected_url = "https://github.com/actions/runner/releases/download/" + tag + "/" + name
    if asset.get("browser_download_url") != expected_url:
        raise RunnerError("URL del paquete fuera de la release oficial actions/runner.")
    digest = asset.get("digest")
    if isinstance(digest, str) and re.fullmatch(r"sha256:[0-9a-fA-F]{64}", digest):
        sha = digest.split(":", 1)[1].lower()
    else:
        # Older official releases put one filename/checksum pair in each table row.
        hashes = set()
        for line in (release.get("body") or "").splitlines():
            if re.search(r"(?<![A-Za-z0-9._-])" + re.escape(name) + r"(?![A-Za-z0-9._-])", line):
                hashes.update(value.lower() for value in re.findall(r"\b[0-9a-fA-F]{64}\b", line))
        if len(hashes) != 1:
            raise RunnerError("No hay un SHA256 oficial inequívoco; descarga rechazada.")
        sha = hashes.pop()
    if type(asset.get("size")) is not int or not 0 < asset["size"] <= 1024 ** 3:
        raise RunnerError("Tamaño del paquete oficial inválido.")
    return {"name": name, "url": expected_url, "sha256": sha, "size": asset["size"], "version": tag}


def verified_download(asset: dict, destination: Path) -> None:
    digest = hashlib.sha256()
    size = 0
    try:
        request = urllib.request.Request(asset["url"], headers={"User-Agent": "MIDAS-runner-installer"})
        with urllib.request.urlopen(request, timeout=60) as response, destination.open("xb") as output:
            while True:
                chunk = response.read(1024 * 1024)
                if not chunk:
                    break
                size += len(chunk)
                if size > asset["size"]:
                    raise RunnerError("El paquete supera el tamaño oficial; no se extrae.")
                digest.update(chunk)
                output.write(chunk)
    except RunnerError:
        raise
    except Exception:
        raise RunnerError("No se pudo descargar el paquete oficial; no se instaló.") from None
    if size != asset["size"] or digest.hexdigest() != asset["sha256"]:
        raise RunnerError("SHA256 o tamaño incorrecto; el paquete no se extrae ni ejecuta.")


def extract_verified(archive: Path, destination: Path) -> None:
    root = destination.resolve()
    forbidden = {".runner", ".credentials", ".credentials_rsaparams", ".service", MARKER}
    with tarfile.open(archive, "r:gz") as package:
        members = package.getmembers()
        for item in members:
            target = (root / item.name).resolve()
            if (Path(item.name).is_absolute() or target != root and root not in target.parents or
                    Path(item.name).name in forbidden or not
                    (item.isfile() or item.isdir() or item.issym() or item.islnk())):
                raise RunnerError("Ruta o tipo no permitido dentro del paquete del runner.")
            if item.issym() or item.islnk():
                link = ((target.parent if item.issym() else root) / item.linkname).resolve()
                if Path(item.linkname).is_absolute() or (link != root and root not in link.parents):
                    raise RunnerError("Enlace del paquete fuera del directorio dedicado.")
        package.extractall(destination, members=members)


def read_installation(directory: Path) -> dict | None:
    if directory.is_symlink():
        raise RunnerError("El directorio del runner no puede ser un enlace simbólico.")
    if not directory.exists():
        return None
    marker = directory / MARKER
    if not marker.is_file() or marker.is_symlink():
        raise RunnerError("El directorio ya existe sin identificación MIDAS; no se sobrescribe.")
    try:
        record = json.loads(marker.read_text())
        if (record.get("repository") != REPO or
                not re.fullmatch(r"midas-mac-[A-Za-z0-9_-]+", record.get("name", ""))):
            raise ValueError()
        if (directory / ".runner").exists():
            configured = json.loads((directory / ".runner").read_text())
            if (configured.get("gitHubUrl", "").rstrip("/").lower() != REPO_URL.lower() or
                    configured.get("agentName") != record["name"] or
                    type(configured.get("agentId")) is not int):
                raise ValueError()
            record["runner_id"] = configured["agentId"]
    except (ValueError, TypeError, OSError):
        raise RunnerError("El runner existente no coincide con MIDAS; no se toca su configuración.") from None
    return record


def preflight(env: dict, install_deps: bool) -> None:
    require_mac()
    for executable in ("git", "gh", "brew"):
        if not shutil.which(executable, path=env["PATH"]):
            raise RunnerError("Falta " + executable + ". Instálelo antes; Homebrew no se instala automáticamente.")
    command(["git", "--version"], env, "Comprobación de Git / Command Line Tools")
    missing = []
    if not shutil.which("jq", path=env["PATH"]):
        missing.append("jq")
    try:
        libomp_prefix = command(["brew", "--prefix", "libomp"], env, "Comprobación de libomp").strip()
        has_libomp = (Path(libomp_prefix) / "lib" / "libomp.dylib").is_file()
    except RunnerError:
        has_libomp = False
    if not has_libomp:
        missing.append("libomp")
    if missing:
        if not install_deps:
            raise RunnerError("Faltan dependencias: " + ", ".join(missing) + ". Use --install-deps.")
        command(["brew", "install", *missing], env, "Instalación de dependencias Homebrew", timeout=900)
    command(["jq", "--version"], env, "Comprobación de jq")
    libomp_prefix = command(["brew", "--prefix", "libomp"], env, "Comprobación de libomp").strip()
    if not (Path(libomp_prefix) / "lib" / "libomp.dylib").is_file():
        raise RunnerError("libomp no está instalado; el runtime ML no está preparado.")


@contextlib.contextmanager
def installation_lock(directory: Path):
    base = directory.parent
    if base.is_symlink():
        raise RunnerError("El directorio dedicado MIDAS no puede ser un enlace simbólico.")
    base.mkdir(parents=True, exist_ok=True, mode=0o700)
    with (base / ".installer.lock").open("a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise RunnerError("Ya hay otra instalación o activación MIDAS en este Mac.") from None
        try:
            yield
        finally:
            fcntl.flock(lock, fcntl.LOCK_UN)


def install_runner(gh: GitHub, directory: Path) -> dict:
    record = read_installation(directory)
    if record is None:
        asset = release_asset(gh.api("repos/actions/runner/releases/latest"))
        record = {"repository": REPO, "name": "midas-mac-" + uuid.uuid4().hex[:8],
                  "version": asset["version"], "sha256": asset["sha256"]}
        with tempfile.TemporaryDirectory(prefix=".midas-package-", dir=directory.parent) as temp:
            staging = Path(temp)
            archive = staging / "runner.tar.gz"
            verified_download(asset, archive)
            unpacked = staging / "unpacked"
            unpacked.mkdir(mode=0o700)
            extract_verified(archive, unpacked)
            if not (unpacked / "config.sh").is_file():
                raise RunnerError("El paquete no contiene config.sh.")
            (unpacked / MARKER).write_text(json.dumps(record, indent=2) + "\n")
            unpacked.rename(directory)
    if "runner_id" not in record:
        require_external_approval(gh)
        require_no_external_runs(gh)
        registration = gh.api(API + "/actions/runners/registration-token", method="POST")
        token = registration.get("token")
        if not isinstance(token, str) or not token or any(char.isspace() for char in token):
            raise RunnerError("GitHub no devolvió un token de registro válido.")
        try:
            command([str(directory / "config.sh"), "--unattended", "--url", REPO_URL,
                     "--token", token, "--labels", "midas", "--name", record["name"],
                     "--work", "_work"], gh.env, "Configuración del runner", cwd=directory, timeout=180)
        finally:
            # No token in a file, printed command, log, error, or lasting environment.
            registration.clear()
            token = None
        record = read_installation(directory)
        if not record or "runner_id" not in record:
            raise RunnerError("Registro no confirmado; use --status antes de repetir.")
    if not (directory / "svc.sh").is_file():
        raise RunnerError("No existe svc.sh después del registro.")
    require_external_approval(gh)
    require_no_external_runs(gh)
    if not (directory / ".service").exists():
        command([str(directory / "svc.sh"), "install"], gh.env, "Instalación del LaunchAgent", cwd=directory)
    current = matching_runner(gh.runners(), record)
    if current is None or current.get("status") != "online":
        command([str(directory / "svc.sh"), "start"], gh.env, "Arranque del LaunchAgent", cwd=directory)
    return record


def matching_runner(runners: list[dict], record: dict) -> dict | None:
    for runner in runners:
        if runner.get("id") == record.get("runner_id") and runner.get("name") == record.get("name"):
            return runner
    return None


def require_online(gh: GitHub, record: dict, *, idle: bool = True) -> dict:
    runner = matching_runner(gh.runners(), record)
    labels = {item.get("name", "").lower() for item in runner.get("labels", [])} if runner else set()
    if not runner or runner.get("status") != "online" or not LABELS.issubset(labels):
        raise RunnerError("El runner MIDAS todavía no está online con las etiquetas necesarias.")
    if idle and runner.get("busy") is not False:
        raise RunnerError("El runner MIDAS está ocupado o no confirma disponibilidad; selector sin cambios.")
    return runner


def wait_online(gh: GitHub, record: dict, seconds: int = 45) -> dict:
    deadline = time.monotonic() + seconds
    while True:
        try:
            return require_online(gh, record, idle=False)
        except RunnerError:
            if time.monotonic() >= deadline:
                raise RunnerError("El runner no confirmó online a tiempo; selector sin cambios. Consulte --status.") from None
            time.sleep(3)


def activate(gh: GitHub, record: dict | None, *, hosted: bool = False,
             cancel_unstarted: bool = False, cancellation_report: dict | None = None) -> dict:
    report = cancellation_report if cancellation_report is not None else {
        "cancel_requested_ids": [], "cancelled_ids": []}
    desired = "hosted" if hosted else "mac"
    previous = gh.selector()
    if not hosted:
        if not record:
            raise RunnerError("No hay instalación MIDAS local verificada.")
        require_online(gh, record, idle=previous != "mac")
        require_external_approval(gh)
        require_no_external_runs(gh)
    if previous == desired or (hosted and previous != "mac"):
        return {"status": "already_selected", "selector": previous or "hosted",
                "execution_proven": False}
    sha = verify_main_routing(gh)
    if cancel_unstarted:
        cancel_idle_runs(gh, report)
    require_quiet(gh)
    if not hosted:
        require_online(gh, record)
    if gh.main_sha() != sha:
        raise RunnerError("main cambió durante la comprobación; selector sin cambios. Repita la comprobación.")
    # Repeat immediately before changing the selector. GitHub has no transactional
    # compare-and-set spanning a variable and the Actions queue; keep workflow locks.
    require_quiet(gh)
    gh.set_selector(desired)
    return {"status": "selector_changed", "selector": desired, "previous": previous,
            "main_sha": sha, "execution_proven": False, "jobs_dispatched": 0, **report}


def status(gh: GitHub, directory: Path) -> dict:
    local = read_installation(directory)
    runners = []
    for runner in gh.runners():
        labels = {label.get("name", "").lower() for label in runner.get("labels", [])}
        if LABELS.issubset(labels):
            runners.append({key: runner.get(key) for key in ("id", "name", "status", "busy")})
    try:
        sha = verify_main_routing(gh)
        routing = {"ready": True, "main_sha": sha}
    except RunnerError as error:
        routing = {"ready": False, "reason": str(error)}
    policy = gh.api(APPROVAL_ENDPOINT).get("approval_policy")
    return {"repository": REPO, "selector": gh.selector() or "hosted",
            "local_installation": local, "midas_runners": runners, "main_routing": routing,
            "external_approval_policy": policy,
            "blocking_runs": blocking_runs(gh), "execution_proven": False}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--status", action="store_true", help="Inspección sin modificar nada")
    modes.add_argument("--activate", action="store_true", help="Instalar/arrancar y activar tras las comprobaciones")
    modes.add_argument("--hosted", action="store_true", help="Volver a Ubuntu sin parar ni cancelar trabajos")
    parser.add_argument("--dry-run", action="store_true", help="Mostrar plan puro, sin consultas ni cambios")
    parser.add_argument("--install-deps", action="store_true", help="Permitir brew install jq/libomp si faltan")
    parser.add_argument("--cancel-unstarted", action="store_true",
                        help="Opt-in: cancelar intentos main afectados que todavía no hayan arrancado")
    args = parser.parse_args(argv)
    if args.cancel_unstarted and not (args.activate or args.hosted):
        parser.error("--cancel-unstarted requiere --activate o --hosted")
    mode = "status" if args.status else "hosted" if args.hosted else "activate" if args.activate else "install"
    if args.dry_run:
        print(json.dumps(build_plan(mode, args.install_deps, args.cancel_unstarted), ensure_ascii=False, indent=2))
        return 0
    cancellation_report = {"cancel_requested_ids": [], "cancelled_ids": []}
    try:
        env = clean_environment()
        if not shutil.which("gh", path=env["PATH"]):
            raise RunnerError("Falta gh; instale GitHub CLI y autentique la cuenta institucional.")
        gh = institutional_github(env)
        directory = runner_directory()
        if args.status:
            result = status(gh, directory)
        elif args.hosted:
            with installation_lock(directory):
                result = activate(gh, None, hosted=True, cancel_unstarted=args.cancel_unstarted,
                                  cancellation_report=cancellation_report)
        else:
            # Account validation precedes package or service mutations.
            preflight(env, args.install_deps)
            with installation_lock(directory):
                record = install_runner(gh, directory)
                online = wait_online(gh, record)
                result = activate(gh, record, cancel_unstarted=args.cancel_unstarted,
                                  cancellation_report=cancellation_report) if args.activate else {
                    "status": "runner_online_selector_unchanged", "selector": gh.selector() or "hosted",
                    "runner_id": online["id"], "runner_name": online["name"], "execution_proven": False}
        result.update(cancellation_report)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except RunnerError as error:
        print(json.dumps({"status": "blocked", "reason": str(error), "execution_proven": False,
                          **cancellation_report},
                         ensure_ascii=False), file=sys.stderr)
        return 1
    except Exception as error:
        # No traceback: unexpected exceptions can contain subprocess arguments.
        print(json.dumps({"status": "blocked", "reason": "Error local no confirmado (" +
                          type(error).__name__ + "); consulte --status antes de repetir.",
                          **cancellation_report}), file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
