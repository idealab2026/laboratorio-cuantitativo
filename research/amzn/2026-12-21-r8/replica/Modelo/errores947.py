"""Amazon · Prueba histórica de dos extrapolaciones de actividad.
Ejecutar python3 -B errores947.py para reproducir errores947.json en esta carpeta.
No requiere red, hoja de cálculo ni dependencias ajenas a Python.
"""
import json
from pathlib import Path
from statistics import mean

# Importes en millones de USD para conservar los enteros publicados.
# Fin de periodo, fecha del informe, enlace SEC, ventas del grupo, AWS, EBIT.
# Magnitudes de los últimos doce meses. Para un trimestre, último ejercicio
# más acumulado de este año menos el acumulado comparable anterior.
FILINGS = [
    ('2021-12-31', '2022-02-04', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872422000005/amzn-20211231.htm', 469822, 62202, 24879),
    ('2022-03-31', '2022-04-29', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872422000013/amzn-20220331.htm', 477748, 67140, 19683),
    ('2022-06-30', '2022-07-29', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872422000019/amzn-20220630.htm', 485902, 72070, 15298),
    ('2022-09-30', '2022-10-28', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872422000023/amzn-20220930.htm', 502191, 76498, 12971),
    ('2022-12-31', '2023-02-03', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872423000004/amzn-20221231.htm', 513983, 80096, 12248),
    ('2023-03-31', '2023-04-28', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872423000008/amzn-20230331.htm', 524897, 83009, 13353),
    ('2023-06-30', '2023-08-04', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872423000012/amzn-20230630.htm', 538046, 85410, 17717),
    ('2023-09-30', '2023-10-27', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872423000018/amzn-20230930.htm', 554028, 87931, 26380),
    ('2023-12-31', '2024-02-02', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872424000008/amzn-20231231.htm', 574785, 90757, 36852),
    ('2024-03-31', '2024-05-01', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872424000083/amzn-20240331.htm', 590740, 94440, 47385),
    ('2024-06-30', '2024-08-02', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872424000130/amzn-20240630.htm', 604334, 98581, 54376),
    ('2024-09-30', '2024-11-01', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872424000161/amzn-20240930.htm', 620128, 102974, 60599),
    ('2024-12-31', '2025-02-07', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872425000004/amzn-20241231.htm', 637959, 107556, 68593),
    ('2025-03-31', '2025-05-02', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872425000036/amzn-20250331.htm', 650313, 111786, 71691),
    ('2025-06-30', '2025-08-01', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872425000086/amzn-20250630.htm', 670038, 116378, 76190),
    ('2025-09-30', '2025-10-31', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872425000123/amzn-20250930.htm', 691330, 121932, 76201),
    ('2025-12-31', '2026-02-06', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872426000004/amzn-20251231.htm', 716924, 128725, 79975),
    ('2026-03-31', '2026-04-30', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872426000014/amzn-20260331.htm', 742776, 137045, 85422),
    ('2026-06-30', '2026-07-31', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872426000026/amzn-20260630.htm', 775680, 148404, 93712),
    ('2026-09-30', '2026-10-30', 'https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm', 797455, 161382, 104366),
]
# 10-K de 2023, 2024 y 2025 y 10-Q de 2023T1 a 2026T3.
# Línea Advertising services del cuadro de ventas por productos y servicios.
# Los comparativos de 2022 proceden de informes de 2023. Primer origen 2023T4.
AD_YEAR = {2022:37739, 2023:46906, 2024:56214, 2025:68635}
AD_YTD = {2022:[7877,16634,26182], 2023:[9509,20192,32252],
          2024:[11824,24595,38926], 2025:[13921,29615,47318],
          2026:[17243,37052,56689]}


def levels():
    data = []
    for end, filed, url, sales, aws, ebit in FILINGS:
        year, quarter = int(end[:4]), int(end[5:7]) // 3
        ads = None
        if end >= '2022-12-31':
            if quarter == 4:
                ads = AD_YEAR[year]
            else:
                ads = AD_YEAR[year-1] + AD_YTD[year][quarter-1] - AD_YTD[year-1][quarter-1]
        data.append(dict(end=end, available=filed, source=url, sales=sales, aws=aws,
                         ebit=ebit, ads=ads, rest=sales-aws-ads if ads is not None else None))
    return data


def compare(rows, variable, first, years):
    values = []
    for i in range(first, len(rows)-4*years):
        old, origin, observed = rows[i-4], rows[i], rows[i+4*years]
        assert old['available'] < origin['available'] < observed['available']
        if variable in ('ads','rest'):
            assert origin['available'] >= '2024-02-02'
        a, b, c = (r[variable]/1000 for r in (old, origin, observed))
        assert a > 0 and b > 0
        inc = b + years*(b-a)
        pct = b*(b/a)**years
        values.append(dict(origin=origin['end'], available=origin['available'],
                           target=observed['end'], observed=observed['available'],
                           previous=a, current=b, actual=c,
                           constant_delta=round(inc,9), constant_rate=round(pct,9),
                           error_delta=round(c-inc,9), error_rate=round(c-pct,9)))
    summary = {}
    for key in ('error_delta', 'error_rate'):
        vec = [v[key] for v in values]
        if vec:
            summary[key] = dict(negative=sum(x<0 for x in vec), positive=sum(x>0 for x in vec),
                                mean=round(mean(vec),6), mae=round(mean(map(abs,vec)),6),
                                min=min(vec), max=max(vec))
    return dict(n=len(values), summary=summary, observations=values)


def results():
    rows = levels()
    long = {str(n): {var: compare(rows,var,4,n) for var in ['sales','aws','ebit']}
            for n in [1,2,3,5]}
    same = {var: compare(rows,var,8,1) for var in ['sales','aws','ads','rest','ebit']}
    assert [long[str(n)]['aws']['n'] for n in [1,2,3,5]] == [12,8,4,0]
    assert all(v['n']==8 for v in same.values())
    return dict(ticker='AMZN', cutoff='2026-12-18',
                units='Millones USD en inputs. Miles de millones USD en predicciones y errores.',
                definition='Error igual a observado menos extrapolado. Un error positivo significa que la extrapolación se quedó corta. MAE es la media de errores absolutos.',
                method='En cada origen t se toman A de t menos un año y B de t, ambos de doce meses. Para n años, se contrastan B + n × (B − A) y B × (B/A)^n contra el mismo dato observado.',
                cautions='Ventanas solapadas, cambio de ritmo de AWS y recuperación de márgenes desde 2022. El grupo se extrapola también de forma directa, de modo que la tasa agregada puede diferir de la suma segmentada. No hay observaciones a cinco años. Estas extrapolaciones mecánicas no son guías de la compañía ni permiten declarar un ganador.',
                sources='Amazon, 10-K y 10-Q. Net sales y Operating income consolidados y net sales de AWS por segmento. Para publicidad se usa Advertising services del desglose de ingresos. Comparativos de 2022 de publicidad recuperados en los informes de 2023. El primer origen de la muestra segmentada es la publicación del 10-K de 2023.',
                inputs=rows, advertisingYear=AD_YEAR, advertisingYTD=AD_YTD,
                years=long, commonOneYear=same)


if __name__ == '__main__':
    Path(__file__).with_suffix('.json').write_text(
        json.dumps(results(),ensure_ascii=False,indent=2,allow_nan=False)+'\n',encoding='utf-8')
