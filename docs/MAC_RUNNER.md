# Runner de MIDAS en el Mac

El Mac puede ejecutar los jobs originales de MIDAS como un runner de GitHub Actions. El motor, los libros y los límites causales siguen siendo los del repositorio `idealab2026/laboratorio-cuantitativo`. El respaldo `clock_wakeup.py` despierta workflows; este runner aporta la máquina que los ejecuta.

## Activación local

Después de integrar este cambio en `main`, ejecuta desde un checkout actualizado del repositorio institucional, en el Mac:

```bash
python3 scripts/install_macos_runner.py --activate --install-deps
```

Para efectuar en la misma ejecución la transición desde intentos antiguos que siguen sin arrancar, se puede autorizar su cancelación limitada:

```bash
python3 scripts/install_macos_runner.py --activate --install-deps --cancel-unstarted
```

Esta opción cancela únicamente intentos de los workflows afectados, de `main` y del repositorio institucional, que sigan sin iniciar jobs en las comprobaciones inmediatamente anteriores. No relanza esas ejecuciones ni reproduce operaciones. Sin la opción, la existencia de una cola sigue bloqueando la transición sin cancelar nada.

El instalador usa únicamente la biblioteca estándar de Python 3.9 o posterior. Requiere macOS ARM64 nativo, el usuario con sesión iniciada, Git/Command Line Tools, GitHub CLI y Homebrew ya instalados. `--install-deps` permite instalar `jq` y `libomp` mediante Homebrew si faltan. Homebrew no se instala automáticamente. Los workflows preparan Python 3.12 y sus entornos de dependencias por job; no hace falta que el Python que ejecuta este instalador sea 3.12. El runtime de ML para macOS requiere Apple Silicon y `libomp`.

La cuenta `idealab2026` debe estar guardada y autorizada en `gh`, con permiso para administrar runners, variables y la política de aprobación de este repositorio. El instalador selecciona su credencial **solo para sus procesos de GitHub CLI**, verifica `gh api user` y conserva la cuenta global que usen otros proyectos. Nunca pide pegar una credencial en el chat. Rechaza tokens heredados en `GH_TOKEN`, `GITHUB_TOKEN` o sus variantes Enterprise para evitar una identidad ambigua.

La instalación queda separada en:

```text
~/Library/Application Support/IdeaLabMIDAS/actions-runner
```

No sustituye otro runner, no usa el repositorio personal y no registra la máquina a nivel de cuenta. El runner se registra exclusivamente en el repositorio institucional, con un nombre aleatorio `midas-mac-xxxxxxxx`, sin el nombre personal del equipo, y las etiquetas `self-hosted`, `macOS`, `ARM64` y `midas`. La etiqueta personalizada es `midas`; las otras tres las asigna el runner oficial. Un directorio previo sin identificación MIDAS o configurado para otro destino provoca un bloqueo.

## Comprobaciones antes de activar

El instalador descarga la última release estable `osx-arm64` de `actions/runner`. Exige un SHA256 oficial inequívoco, procedente del digest del asset o de su fila de checksums en la release, verifica los bytes y solo después extrae y ejecuta el paquete. No hay una opción para omitir el checksum.

Antes de registrar o arrancar el servicio, exige `approval_policy=all_external_contributors` en GitHub. Si la política es menos estricta, la ajusta y vuelve a leerla; si no puede hacerlo, se detiene. También bloquea el arranque ante ejecuciones externas o de origen desconocido todavía no terminales, porque cambiar la política no revoca aprobaciones antiguas. Aprobar manualmente una PR externa puede permitir ejecutar su código modificado: esa aprobación sigue requiriendo revisar el código; el instalador no aprueba PRs.

Después registra el runner con un token efímero obtenido en memoria e instala/arranca el LaunchAgent oficial con `svc.sh`, sin `sudo`. La credencial de la cuenta usada por `gh` no se transmite al servicio. El Mac debe permanecer encendido, conectado, sin suspensión y con la sesión iniciada para que el LaunchAgent esté disponible; el instalador no cambia las preferencias de energía.

La variable `MIDAS_EXECUTION_RUNNER` solo cambia a `mac` cuando se cumplen todas estas condiciones:

1. El runner dedicado aparece `online`, con las etiquetas correctas y libre.
2. Los 19 workflows operativos de `main` contienen el enrutado aprobado: solo el repositorio institucional y la referencia `main`, excluyendo eventos de PR, pueden seleccionar el Mac. Los demás jobs conservan `ubuntu-latest`.
3. La política de aprobación de externos sigue confirmada.
4. No hay ejecuciones de los workflows afectados en `queued`, `in_progress`, `waiting`, `pending` o `requested`, incluidas ejecuciones antiguas.
5. `main` no ha cambiado durante la comprobación y una segunda lectura de las colas sigue libre inmediatamente antes del cambio.

GitHub no ofrece una transacción conjunta entre el cambio de variable y la creación de nuevas ejecuciones. Las exclusiones mutuas que ya conservan los workflows siguen siendo necesarias; no se eliminan para activar el Mac.

## Si aparecen trabajos en cola

Sin `--cancel-unstarted`, el instalador imprime los IDs y enlaces bloqueantes y deja el selector sin cambiar. Un job que ya estaba en cola conserva el destino que GitHub evaluó: cambiar la variable no lo traslada al Mac. El instalador no repite ni reproduce ejecuciones antiguas y no reconstruye operaciones que perdieron su ventana de mercado.

`--cancel-unstarted` solo puede acompañar a `--activate` o `--hosted`. Examina todos los candidatos antes de cancelar cualquiera y exige origen institucional, `main`, un evento admitido y estado `queued`, `waiting`, `pending` o `requested`. Consulta los jobs del intento exacto: deben ser cero o estar todos en cola, con `started_at` vacío y sin pasos iniciados o completados. Repite esas lecturas y vuelve a comprobar el run inmediatamente antes del POST de cancelación. Un `in_progress` observado, una procedencia desconocida o un job iniciado bloquean la operación.

GitHub no ofrece una cancelación condicional atómica: puede existir una carrera entre la última lectura y el POST. El instalador nunca solicita la cancelación de un run que haya observado iniciado, y no utiliza cancelación forzada. Espera como máximo 45 segundos a confirmar el estado terminal `cancelled`; una respuesta ambigua, un resultado distinto o un timeout dejan la activación bloqueada. El JSON distingue `cancel_requested_ids` de `cancelled_ids`, también si una comprobación posterior falla. La exclusión de trabajos que arrancasen dentro de esa pequeña carrera no puede garantizarse mediante la API de GitHub.

Se puede inspeccionar cada ID antes de decidir cómo resolverlo:

```bash
gh run view ID --repo idealab2026/laboratorio-cuantitativo
```

Cuando esos jobs sean terminales, se puede repetir el comando de activación. La instalación dedicada se reutiliza sin reemplazar el runner.

## Estado, prueba y retorno a GitHub

Inspección de solo lectura:

```bash
python3 scripts/install_macos_runner.py --status
```

Plan sin consultar GitHub, leer credenciales ni modificar archivos:

```bash
python3 scripts/install_macos_runner.py --activate --dry-run
```

Registrar y arrancar sin cambiar el destino de los workflows:

```bash
python3 scripts/install_macos_runner.py --install-deps
```

Volver a `ubuntu-latest` para futuras ejecuciones:

```bash
python3 scripts/install_macos_runner.py --hosted
```

El retorno también se bloquea si hay ejecuciones operativas no terminales. Puede acompañarse del mismo `--cancel-unstarted` explícito, con las mismas comprobaciones. No detiene el servicio; deja el runner disponible para una activación posterior.

| Resultado del instalador | Lo que demuestra |
| --- | --- |
| `runner_online_selector_unchanged` | GitHub ve conectado el runner; el selector no se ha cambiado. |
| `selector_changed` con `mac` | El destino de futuras ejecuciones compatibles pasa al Mac después de las comprobaciones. |
| `already_selected` | El selector ya tenía el destino pedido; no se ha vuelto a escribir. |
| `blocked` | Hay una condición no resuelta; revisar el motivo y `--status`. Un fallo tras una petición remota puede ser ambiguo, por eso no se repite a ciegas. |

Ninguno de esos resultados demuestra una ejecución económica. El workflow manual `mac-runner-check.yml` permite comprobar un job real en macOS ARM64 y sus dependencias sin ejecutar motores ni modificar libros. Para confirmar operación de MIDAS hacen falta el run operativo, su job en el runner esperado y los recibos/diarios canónicos correspondientes. El instalador devuelve siempre `execution_proven: false` y no dispara esa prueba ni un workflow operativo.

## Dependencias que permanecen

El servicio oficial escucha trabajos de GitHub Actions sin necesitar una sesión de Codex. Sigue dependiendo de GitHub para eventos, cola, permisos, secretos autorizados de los workflows y entrega de jobs. Un `startup_failure` anterior a la creación de jobs puede seguir ocurriendo: disponer del Mac no repara por sí mismo el control de GitHub. Los créditos disponibles de Codex y la disponibilidad de un worker son cuestiones distintas.

Los jobs siguen verificando fuente, calendario, lock, timestamps y liquidaciones. Un runner disponible no habilita fills retrospectivos, evita límites causales ni demuestra que una cartera haya operado. Los libros canónicos se publican por los mismos workflows existentes.

## Referencias oficiales

- [Registrar runners self-hosted](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/add-runners).
- [Instalar el runner como servicio en macOS](https://docs.github.com/en/actions/how-tos/manage-runners/self-hosted-runners/configure-the-application?platform=mac).
- [Releases oficiales de actions/runner](https://github.com/actions/runner/releases).
- [Digest SHA256 de assets de releases](https://docs.github.com/en/rest/releases/assets).
- [Estados y consulta de ejecuciones](https://docs.github.com/en/rest/actions/workflow-runs).
- [Política de aprobación de workflows desde forks](https://docs.github.com/en/rest/actions/permissions).
