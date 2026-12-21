from motor import *
tests=[('qrev',239),('qeb',32.5),('qaws',.35),('qads',.21),('cap26',230),
('qeb',27),('require',1),('ga0',.38),('ga1',.39),('cap26',205),
('qaws',.44),('gd2',.185),('util',.78858430823),('gr0',.09),('cap26',260),
('qads',.11),('budget0',0),('budget1',390),('line',0),('budget3',300),
('ga0',.35),('util',.8),('slip',.20),('forfeit',.1),('retain',.3),
('ga1',.35),('grant',0),('cashshock',100),('conv',650),('cashshock',70),
('cap26',224),('vendor',80),('vendor',35),('portcut',1),('unpaid',0),
('require',0),('newsbc',.8),('sbc',.033),('rep',1.2),('growth',0),
('qrev',247),('risk',.04),('slowlife',30),('fastlife',6),('require',1),
('rep',1.2),('sbc',None),('lifea',10),('util',1),('wc',.05),
('spot',0),('g',.2),('lifea',0),('roe',0),('conv',None),
('roe',0),('ocfmult',None),('mult',None),('g',.015),('spot',None),
('portcut',1),('mult',25),('ocfmult',14),('antcall',0),('qeb',None),
('ga0',None),('ga1',None),('require',None),('upcap',.06),('prem',.04),
('slip',.3),('delta',.02),('eps',-.02),('qrev',249),('ga0',.41),
('vendor',80),('gd1',.24),('gr4',.02),('utilb',.7),('cover',.5),
('util',.78858430823),('forfeit',.15),('newsbc',0),('retain',.25),('cap26',None),
('mult',25),('arrears',35),('ocfmult',10),('fastlife',4),('spot',210),
('cashshock',80),('tax',.35),('rep',1.5),('antval',1),('slip',.25),
('g',.03),('line',10),('front',1),('delay',1),('budget2',0)]
tests=[('g' if k=='growth' else k,v) for k,v in tests]
if __name__=='__main__':
 result=[]
 for t,(k,v)in enumerate(tests):
  j=t%5;d=run(j,{k:v})[0]
  result.append([j,k,v,{x:d[x]for x in ['status',*run()[4].keys()]}])
 (root/'casos.json').write_text(json.dumps(result,ensure_ascii=False))

