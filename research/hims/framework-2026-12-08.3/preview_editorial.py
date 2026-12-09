#!/usr/bin/env python3
"""Actual Chromium candidate preview, not production publication or G05 approval."""
from pathlib import Path
from collections import Counter
import hashlib, json, os, re, shutil, subprocess, sys, unicodedata
import xml.etree.ElementTree as ET
from playwright.sync_api import sync_playwright

ROOT=Path(__file__).resolve().parent
OUT=Path(sys.argv[1] if len(sys.argv)>1 else "thesis-editorial-preview").resolve()
OUT.mkdir(parents=True,exist_ok=True)
md=(ROOT/"HIMS.md").read_text(encoding="utf-8")
html=(ROOT/"HIMS-review.html").read_text(encoding="utf-8")
manifest=json.loads((ROOT/"FIGURES.json").read_text(encoding="utf-8"))
migration=json.loads((ROOT/"MIGRATION.json").read_text(encoding="utf-8"))
checks=[]
def check(name, passed, detail):
    checks.append(dict(check=name,passed=bool(passed),detail=detail))
    print(("PASS " if passed else "FAIL ")+name+": "+str(detail)[:1800],flush=True)

def cells(s):
    return [x.strip().replace(r"\|","|") for x in re.split(r"(?<!\\)\|",s.strip()[1:-1])]
lines=md.splitlines()
tables=[]; errors=[]; i=0
while i<len(lines):
    if not lines[i].strip().startswith("|"):
        i+=1; continue
    a=i
    while i<len(lines) and lines[i].strip().startswith("|"): i+=1
    block=[cells(x) for x in lines[a:i]]
    if len(block)<3 or not all(re.fullmatch(r":?-{3,}:?",v) for v in block[1]) or any(len(x)!=len(block[0]) for x in block) or any(not x.strip().endswith("|") for x in lines[a:i]):
        errors.append(a+1)
    else: tables.append([block[0],*block[2:]])
check("GFM tables valid",not errors and len(tables)==migration["editorial"]["tables"]["blocks"],{"tables":len(tables),"invalid_lines":errors,"rows":sum(len(t)-1 for t in tables)})
refs=re.findall(r"^!\[[^\]]+\]\((figures/[^)]+\.svg)\)$",md,re.M)
assets=[z["path"] for f in manifest["families"] for z in f["panels"]]
invalid=[]
for path in assets:
    f=ROOT/path
    try:
        content=f.read_text(encoding="utf-8")
        ET.fromstring(content)
        if content not in html: invalid.append(path+" differs from inline SVG")
    except (OSError,ET.ParseError) as e: invalid.append(path+" "+str(e))
check("All local SVG panels present, valid XML, identical to inline SVG",Counter(refs)==Counter(assets) and not invalid,{"panels":len(refs),"families":len(manifest["families"]),"invalid":invalid})
receipt=subprocess.run(["node",str(ROOT/"render_sankeys.mjs"),"--check"],capture_output=True,text=True)
check("Sankey reconciliation and deterministic SVG generation",receipt.returncode==0,receipt.stdout+receipt.stderr)
receipt_detail=subprocess.run(["node",str(ROOT/"render_sankey_details.mjs"),"--check"],capture_output=True,text=True)
check("Sankey detail: FY2025/Q3 source and Note 18 reconciliation",receipt_detail.returncode==0,receipt_detail.stdout+receipt_detail.stderr)
receipt_g01=subprocess.run(["python3",str(ROOT/"reproduce_g01_primary_checks.py")],capture_output=True,text=True)
check("G01 issuer-return comparisons and source register",receipt_g01.returncode==0,receipt_g01.stdout+receipt_g01.stderr)
chrome=next((x for x in (os.getenv("MIDAS_PDF_BROWSER"),shutil.which("google-chrome"),shutil.which("google-chrome-stable"),shutil.which("chromium"),shutil.which("chromium-browser")) if x),None)
if not chrome: raise SystemExit("No Chromium browser")
desktop_js=r"""() => {
 const root=document.documentElement;
 const figures=[...document.querySelectorAll(".figure-panel svg")];
 const clipped=[];
 for(const svg of figures){
   const b=svg.getBoundingClientRect();
   for(const t of svg.querySelectorAll("text")){
     const a=t.getBoundingClientRect();
     if(a.width>0&&a.height>0&&(a.left<b.left-2||a.right>b.right+2||a.top<b.top-2||a.bottom>b.bottom+2))
       clipped.push({asset:svg.parentElement.dataset.asset,label:t.textContent.slice(0,100),overflow:Math.round(Math.max(b.left-a.left,a.right-b.right,b.top-a.top,a.bottom-b.bottom))});
   }
 }
 const badP=[...document.querySelectorAll("p")].filter(p=>getComputedStyle(p).textAlign!=="justify");
 return {viewport:root.clientWidth,width:root.scrollWidth,paragraphs:document.querySelectorAll("p").length,badParagraphs:badP.length,figures:figures.length,zero:figures.filter(s=>{const b=s.getBoundingClientRect();return b.width<=0||b.height<=0}).length,clipped};
}"""
with sync_playwright() as pw:
    browser=pw.chromium.launch(executable_path=chrome,headless=True,args=["--no-sandbox","--disable-dev-shm-usage","--disable-background-networking"])
    page=browser.new_page(viewport={"width":1365,"height":920},device_scale_factor=1)
    page.goto((ROOT/"HIMS-review.html").as_uri(),wait_until="load")
    page.wait_for_function("document.documentElement.dataset.editorialReady === 'true'")
    page.evaluate("document.fonts.ready")
    desktop=page.evaluate(desktop_js)
    check("Desktop width, justified paragraphs and all SVG panels",desktop["width"]<=desktop["viewport"]+2 and desktop["badParagraphs"]==0 and desktop["zero"]==0 and desktop["figures"]==len(assets),{k:v for k,v in desktop.items() if k!="clipped"})
    check("SVG labels within graphic bounds (desktop)",not desktop["clipped"],{"clipped":desktop["clipped"]})
    sankey_labels=page.evaluate(r"""() => {
      const bad=[];let count=0;
      for(const id of ["chart-business_sankey","chart-income_sankey","chart-business_sankey-detail","chart-income_sankey-fy2025","chart-income_sankey-nature","chart-income_sankey-nonop"]){
        const nodes=[...document.querySelectorAll("#"+id+" svg text")];
        const bounds=nodes.map(n=>({label:n.textContent,b:n.getBoundingClientRect()}));
        count+=nodes.length;
        for(let i=0;i<bounds.length;i++)for(let j=i+1;j<bounds.length;j++){
          const a=bounds[i],b=bounds[j];
          const w=Math.min(a.b.right,b.b.right)-Math.max(a.b.left,b.b.left),h=Math.min(a.b.bottom,b.b.bottom)-Math.max(a.b.top,b.b.top);
          if(w>1&&h>1)bad.push([id,a.label,b.label]);
        }
      }
      return {labels:count,overlaps:bad};
    }""")
    check("Sankey labels do not overlap",sankey_labels["labels"]>0 and not sankey_labels["overlaps"],sankey_labels)
    originals=page.evaluate(r"""() => [...document.querySelectorAll(".table-wrap")].filter(w=>!w.closest(".print-panels")).map(w=>[...w.querySelectorAll("tr")].map(r=>[...r.cells].map(c=>c.textContent.trim())))""")
    mismatch=[i+1 for i,(a,b) in enumerate(zip(tables,originals)) if a!=b]
    check("Markdown vs HTML table cells and headers",len(tables)==len(originals) and not mismatch,{"markdown":len(tables),"html":len(originals),"mismatches":mismatch})
    literal_links=page.evaluate(r"""() => {
      const bad=[]; const links=new Set();
      const roots=[...document.querySelectorAll("p,li,td")].filter(e=>!e.closest(".print-panels,svg,script,style,pre,code"));
      for(const root of roots){
        const walker=document.createTreeWalker(root,NodeFilter.SHOW_TEXT);
        while(walker.nextNode()){
          const t=walker.currentNode;
          if(t.parentElement.closest("a,pre,code,svg"))continue;
          if(/https?:\/\/[^\s<>"']+/.test(t.nodeValue))bad.push(t.nodeValue.slice(0,160));
        }
      }
      for(const a of document.querySelectorAll("a[href^='https://'],a[href^='http://']"))if(!a.closest(".print-panels"))links.add(a.getAttribute("href"));
      return {uniqueLinks:links.size,unlinked:bad.slice(0,30),unlinkedCount:bad.length};
    }""")
    check("Literal source URLs are clickable without changing cells",literal_links["unlinkedCount"]==0 and literal_links["uniqueLinks"]>=11,literal_links)
    panel=page.evaluate(r"""() => {
      const bad=[];let total=0;
      for(const w of document.querySelectorAll(".table-wide-screen")){
        const src=[...w.querySelectorAll("tr")].map(r=>[...r.cells].map(c=>c.textContent));
        const container=w.nextElementSibling,got=[];
        if(!container?.classList.contains("print-panels")){bad.push("missing panel");continue;}
        for(const p of container.querySelectorAll(".table-wrap")){
          total++;
          const indices=p.dataset.originalColumns.split(",").map(Number);
          const copy=[...p.querySelectorAll("tr")].map(r=>[...r.cells].map(c=>c.textContent));
          if(indices.length>5||copy.length!==src.length||copy.some((row,j)=>row.some((v,k)=>v!==src[j][indices[k]])))bad.push("cell mismatch");
          got.push(...indices);
        }
        if(new Set(got).size!==src[0].length)bad.push("missing column");
      }
      return {wide:document.querySelectorAll(".table-wide-screen").length,panels:total,bad};
    }""")
    check("Every wide table preserved in print panels",not panel["bad"],panel)
    page.screenshot(path=str(OUT/"desktop-cover.png"))
    for id in ["chart-business_sankey","chart-income_sankey","chart-relative_total_return","chart-business_sankey-detail","chart-income_sankey-fy2025","chart-income_sankey-nature","chart-income_sankey-nonop"]:
        loc=page.locator("#"+id)
        loc.screenshot(path=str(OUT/(id+".png")))
    page.locator("#table-management_peers").scroll_into_view_if_needed()
    page.screenshot(path=str(OUT/"management-table.png"))
    mobile=browser.new_page(viewport={"width":390,"height":844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mobile.goto((ROOT/"HIMS-review.html").as_uri(),wait_until="load")
    mobile.wait_for_function("document.documentElement.dataset.editorialReady === 'true'")
    mobile_geometry=mobile.evaluate(desktop_js)
    check("Mobile viewport does not overflow",mobile_geometry["viewport"]==390 and mobile_geometry["width"]<=mobile_geometry["viewport"]+2 and mobile_geometry["zero"]==0, {k:v for k,v in mobile_geometry.items() if k!="clipped"})
    mobile.screenshot(path=str(OUT/"mobile-cover.png"))
    mobile.close()
    # Print the same HTML, with screen-only wide tables replaced by identical
    # column panels. Verify original cells in PDF extraction as well.
    page.emulate_media(media="print")
    page.set_viewport_size({"width":695,"height":1000})
    print_geometry=page.evaluate(r"""() => {
      const visible=[...document.querySelectorAll(".table-wrap")].filter(w=>w.getClientRects().length);
      return {visibleTables:visible.length,overflows:visible.filter(w=>w.scrollWidth>w.clientWidth+3).map(w=>w.querySelector("th")?.textContent),panels:document.querySelectorAll(".print-panels").length};
    }""")
    check("Print tables fit page content width",not print_geometry["overflows"],print_geometry)
    numeric_geometry=page.evaluate(r"""() => {
      const spans=[...document.querySelectorAll("td .midas-number")].filter(s=>s.getClientRects().length);
      const bad=spans.filter(s=>{
        const b=s.getBoundingClientRect(),c=s.closest("td").getBoundingClientRect();
        return b.left<c.left-1||b.right>c.right+1||s.getClientRects().length!==1;
      }).map(s=>s.textContent);
      return {visible:spans.length,overflow:bad.slice(0,30),overflowCount:bad.length};
    }""")
    check("Print standalone decimal literals are contained",numeric_geometry["visible"]>0 and numeric_geometry["overflowCount"]==0,numeric_geometry)
    target=OUT/"HIMS-review.pdf"
    page.pdf(path=str(target),prefer_css_page_size=True,print_background=True,display_header_footer=True,
             header_template="<div></div>",
             footer_template='<div style="font-size:8px;color:#516779;width:100%;text-align:center">MIDAS · HIMS · revisión &nbsp; <span class="pageNumber"></span>/<span class="totalPages"></span></div>')
    browser.close()
check("PDF generated by Chromium",target.is_file() and target.stat().st_size>8000,{"bytes":target.stat().st_size})
def norm(s):
    s=unicodedata.normalize("NFKC",s).casefold().replace("\u00ad","").replace("\ufe0f","")
    return re.sub(r"\s+","",s.translate(str.maketrans({c:"-" for c in "‐‑‒–—−"})))
pdftext=subprocess.run(["pdftotext","-raw",str(target),"-"],check=True,capture_output=True,text=True).stdout
pdfnorm=norm(pdftext)
unique={c for t in tables for row in t for c in row if norm(c)}
missing=[c for c in sorted(unique) if norm(c) not in pdfnorm]
check("PDF table text extraction coverage",not missing,{"unique_cells":len(unique),"missing_count":len(missing),"examples":missing[:25]})
info=subprocess.run(["pdfinfo",str(target)],check=True,capture_output=True,text=True).stdout
n=int(re.search(r"^Pages:\s*(\d+)",info,re.M)[1])
for k in sorted({1,max(1,n//2),n}):
    subprocess.run(["pdftoppm","-f",str(k),"-l",str(k),"-singlefile","-r","110","-png",str(target),str(OUT/f"pdf-page-{k:03}")],check=True)
bbox=subprocess.run(["pdftotext","-bbox",str(target),"-"],check=True,capture_output=True).stdout
root=ET.fromstring(bbox)
out_of_bounds=[]
for i,p in enumerate(root.findall(".//{*}page"),1):
    w,h=float(p.attrib["width"]),float(p.attrib["height"])
    for z in p.findall("{*}word"):
        v=[float(z.attrib[k]) for k in ("xMin","yMin","xMax","yMax")]
        if v[0]<-1 or v[1]<-1 or v[2]>w+1 or v[3]>h+1: out_of_bounds.append((i,z.text,v))
check("PDF text bounds",not out_of_bounds,{"pages":n,"out_of_bounds":out_of_bounds[:20]})
report=dict(schema="midas_editorial_candidate_preview_v1",scope="Chromium candidate only; not institutional web/PDF certification, not independent review",pages=n,checks=checks,
    source_sha256={f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ("HIMS.md","HIMS-review.html","FIGURES.json","MIGRATION.json")},
    pdf_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),all_checks_passed=all(x["passed"] for x in checks),
    visual_review="Screenshots and actual PDF produced. Full human/independent page-by-page visual review still required.")
(OUT/"EDITORIAL_PREVIEW.json").write_text(json.dumps(report,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
print("EDITORIAL SUMMARY "+json.dumps({"pages":n,"checks":len(checks),"passed":sum(x["passed"] for x in checks),"failed":[x["check"] for x in checks if not x["passed"]]},ensure_ascii=False),flush=True)
sys.exit(0 if report["all_checks_passed"] else 1)
