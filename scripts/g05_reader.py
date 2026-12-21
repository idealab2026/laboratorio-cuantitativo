"""Offline DOM checks on the actual installed page at screen and print widths."""
from pathlib import Path
import os
import shutil
from urllib.parse import urlparse
from thesis_contract import require


def render_checks(dist, ticker, *, provisional=False, archive=None):
    from playwright.sync_api import sync_playwright
    dist = Path(dist).resolve()
    site = "/laboratorio-cuantitativo/"
    article = ("revision/" if provisional else "reports/") + ticker + "/index.html"
    allowed = {article, "src/thesis-reader.css", "src/thesis-reader.mjs"}

    def local(route):
        url = urlparse(route.request.url)
        resource = url.path.removeprefix(site)
        if url.hostname != "idealab2026.github.io" or resource not in allowed:
            return route.abort()
        mime = {"html":"text/html", "mjs":"text/javascript", "css":"text/css"}
        route.fulfill(body=(dist/resource).read_bytes(), content_type=mime[resource.rsplit(".",1)[-1]]+"; charset=utf-8")

    chrome = os.getenv("G05_CHROME") or shutil.which("google-chrome") or shutil.which("chromium")
    with sync_playwright() as pw:
        browser = pw.chromium.launch(executable_path=chrome,headless=True)
        try:
            page = browser.new_page(service_workers="block")
            errors = []
            page.on("pageerror", lambda e: errors.append(str(e)))
            page.route("**/*", local)
            page.goto("https://idealab2026.github.io" + site + article)
            page.evaluate("document.fonts.ready")
            require(page.locator(".mr-index .mr-group").count()==13, "índice del lector")
            require(page.locator(".mr-children a").count()==page.locator("[data-mc-key^='main:'],[data-mc-key^='part:']").count(),
                    "índice incompleto")
            for width, medium in [(1366,"screen"),(390,"screen"),(695,"print")]:
                page.set_viewport_size({"width":width,"height":920})
                page.emulate_media(media=medium)
                if archive and medium=="screen":
                    from thesis_archive import exercise
                    exercise(page,archive)
                result = page.evaluate("""() => {
                  const print=matchMedia("print").matches;
                  const two=print||innerWidth>=820;
                  const errors=[];
                  const chapters=document.querySelectorAll("body>section:has(>h2)");
                  for(const chapter of chapters){
                    const copy=chapter.querySelector(".mr-copy");
                    if(!copy || !copy.getBoundingClientRect().width) {errors.push("texto ausente "+chapter.id);continue}
                    const style=getComputedStyle(copy);
                    if(two !== (style.columnCount==="2") || style.textAlign!=="justify" && getComputedStyle(copy.querySelector("p")).textAlign!=="justify")
                      errors.push("columnas "+chapter.id);
                    if(print && Math.abs(parseFloat(style.columnGap)-96*6/25.4)>.15)errors.push("medianil");
                  }
                  if(document.documentElement.scrollWidth>innerWidth+2) errors.push("ancho");
                  const show=el=>!!el && el.getBoundingClientRect().height>0;
                  if(print!==show(document.querySelector(".midas-front"))) errors.push("portada");
                  if(print!==show(document.querySelector("#source-end"))) errors.push("fuentes PDF");
                  if(print===show(document.querySelector("#report-documents")))errors.push("archivo web");
                  for(const grid of document.querySelectorAll(".auxgrid")){
                    const rows=Array.from(grid.querySelectorAll(".auxrow"));
                    const boxes=Array.from(rows[0].children,c=>c.getBoundingClientRect());
                    if(!boxes.length || !boxes[0].width)errors.push("tabla invisible");
                    for(const row of rows.slice(1)){
                      if(row.children.length!==boxes.length)errors.push("columnas auxiliares");
                      Array.from(row.children).forEach((cell,i)=>{
                        const r=cell.getBoundingClientRect(), b=boxes[i];
                        if(!b||Math.abs(r.x-b.x)>1||Math.abs(r.width-b.width)>1)errors.push("alineación auxiliar");
                      });
                    }
                  }
                  for(const svg of document.querySelectorAll("svg[data-midas-sankey]")){
                    const v=svg.viewBox.baseVal;
                    for(const t of svg.querySelectorAll("text")){
                      const b=t.getBBox();
                      if(b.x < -.5 || b.y < -.5 || b.x+b.width > v.width+.5 || b.y+b.height > v.height+.5)errors.push("etiqueta Sankey recortada: "+t.textContent);
                    }
                  }
                  for(const t of document.querySelectorAll("table[data-mc-key],figure[data-mc-key]")){
                    if(!show(t))errors.push(t.id+" oculto");
                  }
                  return errors.slice(0,8)
                }""")
                require(not result, f"{ticker} · {medium} {width} · {result}")
            require(not errors, "error del lector")
        finally:
            browser.close()
    print("G05.04 · navegación, columnas y tablas en escritorio, móvil e impresión",ticker)
