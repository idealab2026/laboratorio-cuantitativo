"""Editorial layer for new or explicitly revised MIDAS deliverables.

The cover uses the ratified record. No live quotes, targets or weighted forecasts
are inferred here. Keep the valuation and the archived master independent.
"""
import base64
from datetime import date
from html import escape
import json
import math
import re

HANDLE = "@IdeaLabES"
# Enable each issuer only when its copy and links have been reviewed.
# Other reports retain their original presentation until their next revision.
EDITIONS = {
    "HIMS": {
        "sector": "Salud digital",
        "date": "2026-12-14",
        "revision": "9.4.5",
        "decision": "Esperar evidencia",
        "summary": ("Hims & Hers vende tratamientos y atención médica por suscripción. "
                    "El retorno central supera por poco el 15 % exigido. "
                    "Para alcanzarlo, la compañía debe mejorar sus márgenes y conseguir capital."),
        "targets": [
            ("Bajista", "bear"), ("Central", "base"),
            ("Alcista", "bull"), ("Plan de la directiva", "plan"),
        ],
        "links": [("6-6", "Dirección"), ("9-1", "Hipótesis"),
                  ("9-5", "Valoración"), ("11-4", "Invalidación")],
    }
}

_FIGURE = re.compile(r'<figure\b[^>]*>.*?</figure>', re.S)
_SVG = re.compile(r'(<svg\b[^>]*\bviewBox="0 0 ([\d.]+) ([\d.]+)"[^>]*>)(.*?)(</svg>)', re.S)


def _watermark(width, height, opacity=".145"):
    # In viewBox coordinates so the signature travels with a copied panel.
    font = min(width * .039, height * .123)
    x, y = width*.57, height*.49
    return (f'<text data-midas-mark="panel" aria-hidden="true" x="{x:.2f}" y="{y:.2f}" '
            f'transform="rotate(-16 {x:.2f} {y:.2f})" text-anchor="middle" '
            f'style="pointer-events:none;user-select:none;fill:#173f60;opacity:{opacity};'
            f'font:700 {font:.2f}px Arial,sans-serif;letter-spacing:.025em">{HANDLE}</text>')


def sign_figures(html):
    """Mark each full panel. A set of small bar primitives forms one graph."""
    if 'data-midas-mark=' in html:
        raise ValueError("Duplicate chart signature")
    def figure(match):
        fragment = match[0]
        if 'class="choice-bars"' in fragment.partition(">")[0]:
            if not re.search(r'<svg\b', fragment):
                raise ValueError("Missing bar series")
            return fragment[:-9] + (
                '<span data-midas-mark="series" aria-hidden="true">'
                + HANDLE + '</span></figure>')
        def svg(m):
            width, height = float(m[2]), float(m[3])
            if min(width, height) <= 0:
                raise ValueError("Empty chart viewBox")
            return m[1]+m[4]+_watermark(width, height)+m[5]
        signed, n = _SVG.subn(svg, fragment)
        if not n or n != fragment.count("<svg"):
            raise ValueError("Unmarked panel in "+fragment[:75])
        return signed

    result, count = _FIGURE.subn(figure, html)
    if not count or count != html.count("<figure"):
        raise ValueError("Missing or nested thesis figure")
    return result


# A4 furniture lives in the page margins. Page one has its own larger masthead.
# Chart signatures remain independent from the four light page watermarks.
IDENTITY_STYLE = """
figure.choice-bars:has(>[data-midas-mark]){position:relative}
figure.choice-bars>[data-midas-mark="series"]{position:absolute;pointer-events:none;user-select:none;
 left:55%;top:54%;transform:translate(-50%,-50%) rotate(-16deg);color:#163b5a;opacity:.17;
 font:700 clamp(14px,2.4vw,25px)/1 Arial,sans-serif;letter-spacing:.025em}
.midas-page-signature,.midas-front{display:none}
@media print{
 @page{
  @top-left{content:url('$logo');text-align:left;vertical-align:middle}
  @top-right{content:"MIDAS    /    $symbol";color:#153957;font:700 8.5pt Arial;letter-spacing:1.2pt}
  @bottom-left{content:"$account";color:#244974;font:bold 9.5pt Arial;letter-spacing:.3pt}
 }
 @page :first{@top-left{content:none}@top-right{content:none}}
 .midas-page-signature{display:grid;grid-template-columns:repeat(2,1fr);grid-template-rows:repeat(2,1fr);
  position:fixed;inset:0;align-items:center;text-align:center;font:700 34pt/1.2 Arial,sans-serif;
  color:#153957;z-index:20;opacity:.053;user-select:none;pointer-events:none}
 .midas-page-signature span{display:block;transform:rotate(-30deg)}
 /* Leave the navy title band clear so the entire handle is visible. */
 .midas-page-signature span:nth-child(-n+2){transform:translateY(23mm) rotate(-30deg)}
 figure.choice-bars>[data-midas-mark="series"]{font-size:15pt}
}
"""


def _num(v, decimals=2):
    if not math.isfinite(v):
        raise ValueError("Non-finite executive indicator")
    return f"{v:,.{decimals}f}".translate(str.maketrans(",.",".,"))


def _date(value):
    return date.fromisoformat(value).strftime("%d/%m/%Y")


def _scenario_plot(rows, ref, currency="USD"):
    """Prices share a zero origin. The line marks the dated reference."""
    scale = 258 / (math.ceil(max([ref]+[r[1] for r in rows if r[1] is not None])/5)*5)
    x0 = 138
    ref_x = x0+ref*scale
    pieces = ['<svg viewBox="0 0 640 164" role="img" aria-label="Precio de salida y rentabilidad anual por escenario">',
              '<g fill="#4a667b" font-size="10.6" font-weight="700" letter-spacing="1">',
              '<text x="0" y="12">ESCENARIO</text>',
              f'<text x="{ref_x:.2f}" y="12" text-anchor="middle">REF. {_num(ref)}</text>',
              f'<text x="519" y="12" text-anchor="end">{currency} / ACCIÓN</text>',
              '<text x="637" y="12" text-anchor="end">CAGR</text></g>',
              '<rect x="0" y="55" width="640" height="32" fill="#eaf4f2" rx="3"/>']
    colors = {"bear":"#9d573e","base":"#11695f","bull":"#204d72","plan":"#9a722c"}
    for i, (name, price, ret, key) in enumerate(rows):
        y = 37+i*34
        color = colors[key]
        if price is None or ret is None:
            if price is not None or ret is not None or key == "base":
                raise ValueError("Incomplete valuation and return pair")
            pieces.append(f'<g font-size="13" fill="#13334c"><text x="6" y="{y+5}">{escape(name)}</text>'
                          f'<text x="149" y="{y+5}" fill="{color}">Sin valoración</text>'
                          f'<text x="519" y="{y+5}" text-anchor="end">N/D</text>'
                          f'<text x="637" y="{y+5}" text-anchor="end">N/D</text></g>')
            continue
        x = x0+price*scale
        weight = 700 if key == "base" else 500
        pieces.append(f'<g font-size="14" font-weight="{weight}" fill="{color if key=="base" else "#13334c"}">'
                      f'<text x="6" y="{y+5}" font-size="{12 if key=="plan" else 14}">{escape(name)}</text>'
                      f'<line x1="{x0}" x2="396" y1="{y}" y2="{y}" stroke="#d7e1e5" stroke-width="2"/>'
                      f'<line x1="{x0}" x2="{x:.2f}" y1="{y}" y2="{y}" stroke="{color}" stroke-width="4"/>'
                      f'<circle cx="{x:.2f}" cy="{y}" r="5" fill="{color}"/>'
                      f'<text x="519" y="{y+5}" text-anchor="end">{_num(price)}</text>'
                      f'<text x="637" y="{y+5}" text-anchor="end">{_num(100*ret)} %</text></g>')
    pieces.append(f'<path d="M{ref_x:.2f} 20V154" stroke="#74899b" stroke-dasharray="3,3" stroke-width="1.25"/>')
    pieces.append(_watermark(640,164,".15"))
    return "".join(pieces)+'</svg>'


def executive_cover(root, ticker):
    profile = EDITIONS[ticker]
    reviews = json.loads((root/"docs/THESIS_94_REVIEWS.json").read_text(encoding="utf-8"))
    report = reviews["reports"][ticker]
    records = json.loads((root/"data/public-theses.json").read_text(encoding="utf-8"))["records"]
    company = next(x for x in records if x["ticker"] == ticker)
    decision = report["direction_review"]
    cases = decision["official"]
    base = next(s for s in decision["path"] if s["kind"] == "base")
    plan = next(s for s in decision["path"] if s["kind"] == "plan")
    price, rate, entry, ref = report["price_usd"], report["cagr_pct"], report["entry_15"], report["ref"]
    if (company["referenceDate"] != report["as_of"] or company["referencePrice"] != ref
            or len(cases) != len(profile["targets"]) or not base["feasible"]
            or any(abs(x-y)>1e-6 for x,y in [(price,base["price"]),(rate,base["cagr"]*100),
                                              (entry,base["entry"]),(cases[1][0],price)])):
        raise ValueError("Unreconciled cover indicators")
    rows = []
    for (name,key), row in zip(profile["targets"], cases):
        if row[5] != "Condicional" or not row[0] > 0:
            raise ValueError("Review inactive case before printing "+key)
        rows.append((name, row[0], row[2], key))
    detail = f"""      <div class="mf-caption">El plan de la directiva exige ambas metas de 2030. <a href="#sub-9-10-1">Éxito extraordinario · 9.10.1</a> · {_num(company["extraordinaryTarget"])} USD · {_num(company["extraordinaryCagr"])} %.</div>
      <div class="mf-focus">
        <div><strong>La clave del margen</strong>La Base mantiene los {_num(base["sales"],0)} MUSD de ingresos previstos para 2030. El margen bruto del {_num(100*base["gross"])} % deja el EBITDA ajustado en {_num(base["adjusted"],0)} MUSD, frente a los {_num(plan["adjusted"],0)} MUSD del plan.</div>
        <div><strong>Qué vigilar</strong>El coste por abonado y el acceso a capital. La Base exige captar {_num(base["raised"],1)} MUSD mediante {_num(base["shares"])} millones de acciones nuevas. Sin financiación suficiente, se suspende la valoración.</div>
      </div>"""
    return institutional_cover(root, ticker, dict(company, baseTarget=price, baseCagr=rate,
                               priceFor15=entry), profile, rows, detail)


def institutional_cover(root, ticker, company, profile, rows, detail):
    """One layout for all reviewed issuers. Only the data and two short notes vary."""
    price, rate, entry, ref = (company[k] for k in ("baseTarget","baseCagr","priceFor15","referencePrice"))
    if (len(rows) != 4 or not math.isclose(rows[1][1], price, abs_tol=.005)
            or not math.isclose(rows[1][2]*100, rate, abs_tol=.005)):
        raise ValueError("Unreconciled scenario plot")
    target = _date(company["targetDate"])
    currency = escape(company["currency"])
    logo = (root/"logo.svg").read_text(encoding="utf-8").replace('id="title"', 'id="imprint-title"').replace('aria-labelledby="title"', 'aria-labelledby="imprint-title"')
    links = "".join(f'<a href="#sub-{key}"><b>{key.replace("-", ".")}</b> {escape(title)}</a>' for key,title in profile["links"])
    name = escape(company["company"].removesuffix(", Inc."))
    return f"""<div class="midas-front" aria-label="Portada ejecutiva de {ticker}">
      <div class="mf-mast">{logo}<div>MIDAS &nbsp; / &nbsp; TESIS DE INVERSIÓN<strong>{_date(profile["date"])} &nbsp; · &nbsp; Edición {escape(profile["revision"])}</strong></div></div>
      <div class="mf-hero">
        <div class="mf-orbits" aria-hidden="true"><i></i><i></i><i></i><i></i></div>
        <div class="mf-small">{escape(company["market"])} &nbsp; / &nbsp; {ticker} &nbsp; · &nbsp; {escape(profile["sector"])}</div>
        <div class="mf-title">{name}</div>
        <div class="mf-baseline">Referencia del {_date(company["referenceDate"])} &nbsp; <b>{_num(ref)} {currency}</b>
         <span>Horizonte &nbsp; <b>{target}</b></span></div>
      </div>
      <div class="mf-metrics">
        <div><small>Objetivo central</small><strong>{_num(price)} <em>{currency}</em></strong></div>
        <div><small>CAGR entre fechas</small><strong>{_num(rate)} <em>%</em></strong></div>
        <div><small>Entrada al 15 % anual</small><strong>{_num(entry)} <em>{currency}</em></strong></div>
      </div>
      <div class="mf-view"><strong>{escape(profile["decision"])}</strong><div>{escape(profile["summary"])}</div></div>
      <div class="mf-case"><div class="mf-heading">Escenarios de valoración</div><div class="mf-unit">Salida al {target}</div></div>
      <div class="mf-plot">{_scenario_plot(rows,ref,currency)}</div>
{detail}
      <div class="mf-index"><strong>En esta tesis</strong>{links}</div>
    </div>"""


COVER_STYLE = """
@media print{
 .midas-front,.midas-front *{box-sizing:border-box;print-color-adjust:exact;-webkit-print-color-adjust:exact}
 .midas-front{display:flex;flex-direction:column;justify-content:space-between;position:relative;
  break-after:page;page-break-after:always;break-inside:avoid;width:100%;height:262mm;
  text-align:left;hyphens:none;font:10pt/1.48 Arial,sans-serif;color:#173958;font-variant-numeric:tabular-nums}
 .midas-front>*{flex:0 0 auto}
 .midas-front .mf-mast{display:flex;justify-content:space-between;align-items:center;margin-bottom:1mm;
  text-align:right;font-size:8pt;letter-spacing:1.55pt;font-weight:bold}
 .mf-mast svg{display:block;width:40mm;height:auto}
 .mf-mast strong{display:block;font:normal 8.6pt/1.6 Arial,sans-serif;letter-spacing:.25pt;color:#53697e}
 .mf-hero{position:relative;isolation:isolate;overflow:hidden;padding:7.7mm 8mm;
  border-top:1.25mm solid #b8944d;background:#102e4c;color:white}
 .mf-orbits{position:absolute;z-index:-1;right:-11mm;top:-19mm;width:68mm;height:68mm}
 .mf-orbits i{position:absolute;width:100%;height:100%;border:.42mm solid #376078;border-radius:50%}
 .mf-orbits i:nth-child(2){transform:translate(8mm,6mm)}
 .mf-orbits i:nth-child(3){transform:translate(16mm,12mm);border-color:#56878a}
 .mf-orbits i:nth-child(4){transform:translate(24mm,18mm);border-color:#b79452}
 .mf-small{font:700 9pt/1.15 Arial,sans-serif;letter-spacing:1.4pt;text-transform:uppercase;color:#f1ce86}
 .mf-title{font:700 33pt/1.1 Georgia,serif;letter-spacing:-.7pt;margin:3mm 0 5mm}
 .mf-baseline{display:flex;gap:7mm;font-size:9.6pt;color:#eef6ff}
 .mf-metrics{display:grid;grid-template-columns:repeat(3,1fr);margin:2mm 0}
 .mf-metrics>div{padding-left:6mm;border-left:.3mm solid #c9d6df}
 .mf-metrics>div:first-child{padding-left:0;border-left:none}
 .mf-metrics small{font:600 9.5pt/1.4 Arial,sans-serif;color:#4b6175}
 .mf-metrics strong{display:block;color:#102e4c;font:700 25pt/1.16 Georgia,serif;margin-top:1.2mm}
 .mf-metrics>div:nth-child(2) strong{color:#11685e}
 .mf-metrics em{font:600 11pt/1 Arial,sans-serif}
 .mf-view{border-left:1mm solid #bc9046;background:#f2f5f7;display:grid;grid-template-columns:43mm auto;
  align-items:center;gap:4mm;padding:4.7mm 5.2mm;font-size:10pt;line-height:1.45}
 .mf-view strong{font:700 16.5pt/1.18 Georgia,serif;color:#102e4c}
 .mf-case,.mf-index{display:flex;align-items:baseline;justify-content:space-between}
 .mf-case{border-bottom:.36mm solid #b8944d;margin:1.5mm 0 0;padding:0 0 2mm}
 .mf-heading{font:700 16pt/1.2 Georgia,serif;color:#102e4c}
 .mf-unit,.mf-caption{font-size:8.7pt;color:#496479}
 .mf-plot svg{display:block;width:100%;height:auto;overflow:visible}
 .mf-caption{margin-top:-2mm;line-height:1.38}
 .mf-focus{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:7mm;margin-top:1mm;
  font-size:9.8pt;line-height:1.48;color:#254561}
 .mf-focus>div{padding-top:2.7mm;border-top:.45mm solid #aac2cb;text-align:justify;hyphens:auto}
 .mf-focus strong{display:block;font:700 12pt/1.25 Georgia,serif;margin-bottom:1.8mm;text-align:left;color:#112f4f}
 .midas-front .mf-index{margin-top:1.4mm;padding-top:3mm;border-top:.35mm solid #254561;font-size:9pt}
 .midas-front .mf-index a{color:#1b516d;text-decoration:none}
 .midas-front .mf-index b{color:#856222}
}
"""


def apply_thesis_identity(root, ticker, markup, printing, *, archived=False):
    if ticker not in EDITIONS:
        return markup
    marker = '<header class="review-cover">'
    if markup.count(marker) != 1:
        raise ValueError("Missing or repeated executive anchor")
    cover = executive_cover(root, ticker) if printing else ""
    return sign_figures(markup).replace(marker, identity_layer(root, ticker, cover, archived=archived)+marker, 1)


# Chromium can fragment a block between its label and panel despite break-inside.
# A single-panel chart is an atomic inline box. Long multi-panel figures
# retain their own pagination. Never change the bytes of a signed print master.
FIGURE_PRINT_STYLE = """<style data-midas-figure-print="1">
@media print {
 body.mr-ready figure[data-mc-key^="chart:"]:not(:has(.figure-panel ~ .figure-panel)) {
  display:inline-block!important; vertical-align:top; box-sizing:border-box;
  width:100%; max-width:100%; margin-inline:0; page-break-inside:avoid!important;
  break-inside:avoid-page!important
 }
 figure[data-mc-key^="chart:"] > :is(h4,figcaption:first-child) {
  break-after:avoid-page!important
 }
 figure[data-mc-key^="chart:"] > .figure-panel + figcaption {
  break-before:avoid-page!important
 }
}
</style>"""


def identity_layer(root, ticker, cover="", *, archived=False):
    """Identical folios, watermarks and masthead for every certified report."""
    printing = bool(cover)
    stamps = f"<span>{HANDLE}</span>" * 4
    signature = f'<div class="midas-page-signature" aria-hidden="true">{stamps}</div>'
    logo = (root/"logo.svg").read_text(encoding="utf-8").replace(
        'width="660" height="156"', 'width="112" height="26.47"')
    uri = "data:image/svg+xml;base64," + base64.b64encode(logo.encode()).decode("ascii")
    css = IDENTITY_STYLE.replace("$account", HANDLE).replace("$symbol", ticker).replace("$logo", uri)
    style = "<style>" + css + (COVER_STYLE if printing else "") + "</style>"
    return style + signature + cover + (FIGURE_PRINT_STYLE if printing and not archived else "")
