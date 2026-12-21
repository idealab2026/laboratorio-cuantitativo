"""Vencimientos públicos. USD en miles de millones. El resto de servicio de R4 es una hipótesis."""
from pathlib import Path
import csv
root=Path(__file__).parent
fuentes=["https://www.sec.gov/Archives/edgar/data/1018724/000110465926106322/tm2624614d4_fwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000110465926081334/tm2619352d3_fwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000110465926071456/tm2613616d3_fwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000110465926026393/tm266670d7_fwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000110465926025948/tm266670d5_fwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000110465925113283/tm2530638d2_fwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000119312522294467/d405546dfwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000119312522101798/d362218dfwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000119312521156519/d504007dfwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000119312520157446/d904318dfwp.htm","https://www.sec.gov/Archives/edgar/data/1018724/000119312517264654/d274242d8k.htm","https://homburger.ch/en/news/homburger-advises-amazon-on-its-issuance-of-chf-2-82-bn-in-inaugural-six-tranche-chf-offering","https://www.sec.gov/Archives/edgar/data/1018724/000101872426000040/amzn-20260930.htm","https://www.sec.gov/Archives/edgar/data/1018724/000110465926134848/tm2631152d1_8k.htm","https://cbonds.com/bonds/2186409/"]
fx={'USD':1,'GBP':5.637/4.25,'CHF':3.375/2.82,'CAD':9.834/14,'EUR':16.427/14.5}
notas=[
 ('2027-04-13','USD',2,7),('2027-06-03','USD',1.25,9),('2027-08-22','USD',3.5,10),('2027-12-01','USD',2,6),
 ('2028-03-13','USD',4,4),('2028-03-16','EUR',3,3),('2028-05-12','USD',2.25,8),('2028-11-20','USD',2.5,5),
 ('2029-03-13','USD',4,4),('2029-04-13','USD',1.5,7),('2029-05-28','CHF',.90,11),('2029-06-12','CAD',1.25,2),
 ('2029-07-09','USD',4.25,1),('2029-09','USD',17.5,12),('2029-09-14','GBP',1.25,0),('2029-12-01','USD',1.5,6),
 ('2030-01-15','USD',13,13),('2030-03-16','EUR',2,3),('2030-06-03','USD',2,9),('2030-11-20','USD',2.5,5),
 ('2031-03-13','USD',5,4),('2031-05-12','USD',3,8),('2031-06-12','CAD',2.5,2),('2031-07-09','USD',4.25,1)]
bonds={y:[0.]*4 for y in range(2027,2032)}
for fecha,moneda,imp,src in notas:bonds[int(fecha[:4])][(int(fecha[5:7])-1)//3]+=imp*fx[moneda]
# El anexo hasta 2030 integra cuotas financieras, otros pagos e intereses. Para 2031 se mantiene el saldo residual de 2030 a falta de mejor desglose. No se repite el convertible.
res30=14.667-6.1+13-sum(bonds[2030])
service31=sum(bonds[2031])+res30+5.8
if __name__=='__main__':
 with (root/'vencimientos.csv').open('w')as f:
  w=csv.writer(f);w.writerow(['fecha','divisa','nominal','USD_divisa','principal_USD','fuente','fecha_CHF'])
  for fecha,moneda,imp,src in notas:w.writerow([fecha,moneda,imp,fx[moneda],imp*fx[moneda],fuentes[src],fuentes[14]if moneda=='CHF'else ''])
 print(bonds,service31)

