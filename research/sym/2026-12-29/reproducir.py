"""Symbotic · MIDAS 9.4.7. Guardar junto a calculos.json y ejecutar con Python 3.9 o posterior.
Se puede enviar un objeto JSON a la línea de comandos. Las claves de BASE son las de la hoja.
Los resultados ordinarios son condicionales y Extra es únicamente una prueba de escala.
"""
from pathlib import Path
import json, math, sys
from copy import deepcopy
from datetime import date,timedelta
data=json.loads(Path(__file__).with_name("calculos.json").read_text(encoding="utf-8"))
P=33.23
START=date(2026,9,26)
EXIT=date(2031,9,27)
N=(EXIT-date(2026,12,28)).days/365.2425
D=data["parametros"]
EXOL_EXIT_CONTRIBUTION_MARGIN=.12
EMAA_INITIAL=6000.
EMAA_DEVELOPMENT_DPA=125.
H=data['history']
HIST=[(None,)*8+(r["ventas"],) for r in H]
SECTOR=dict(presion=1.3838356016527058,central=2.0725113861552384,expansion=2.6340828533760874)
A=130.079298+71.361131+403.559196
def shift(a,start,changes,amount):
    for i in changes:a[start+i]+=amount/len(changes)
def trayectoria(fraction,part,exol):
    # La actividad que exceda de pedidos verificables se deja fuera.
    rows=[]
    for year in range(5):
        old=3568-exol if year==0 else (10800*fraction-(3568-exol))/4
        new=0 if year==0 else 5875*part/4
        sales=old+new+exol
        fleet=70+11*year
        sw=fleet*51.574/59
        sv=fleet*135.098/59
        sys_sales=sales-sw-sv
        rows.append(dict(year=2027+year,sales=sales,systems=sys_sales,software=sw,services=sv,
            fleet=fleet,old_core_rpo_assigned=old,emaa_assigned=new,exol_sales=exol,
            gross=sys_sales*.2145+sw*.7496+sv*.1462,opex=511.693*1.02**(year+1)+8.115))
    return rows
CASES={"Bear":trayectoria(.77,.40,97.8),"Base":trayectoria(.85,.60,195.6),"Bull":trayectoria(.95,.75,195.6)}
def normalize_core(data, last):
    sales = last["sales"] - last["exol_sales"]
    ebit = last["ebit"] - EXOL_EXIT_CONTRIBUTION_MARGIN * last["exol_sales"]
    tax = data["anclas"]["tipo_fiscal_economico"]
    growth = data["anclas"]["crecimiento_perpetuo"]
    ronic = data["escenarios"]["Base"]["ronic"]
    cost = data["anclas"]["wacc_dcf"]
    wacc_spread = cost - growth
    if wacc_spread <= 0 or growth >= ronic:
        raise ValueError("Coste de capital y retorno incompatibles con la perpetuidad")
    nopat = (1 + growth) * (ebit - max(0.0, ebit) * tax)
    ratio = data["escenarios"]["Base"]["capex_ratio"] - data["escenarios"]["Base"]["da_ratio"]
    direct = ratio * sales * (1 + growth) + sales * growth * data["escenarios"]["Base"]["wc_incremental"]
    modeled = max(direct, max(0.0, nopat) * growth / ronic)
    fcff = nopat - modeled
    present_terminal_ev = fcff / wacc_spread if fcff > 0 else None
    return {"sales": sales, "ebit": ebit, "terminal_nopat": nopat,
            "terminal_required_investment": modeled, "terminal_fcff": fcff,
            "dcf_exit_ev": present_terminal_ev}

def runoff_continuity(data, rows, core, term, flex):
    """Prueba de agotamiento: reconoce sólo el saldo del techo hasta FY2031."""
    rpo = data["cartera"]
    old_left = rpo["rpo_fy26"] - rpo["exol_rpo"] - sum(r["old_core_rpo_assigned"] for r in rows)
    emaa_left = EMAA_INITIAL - EMAA_DEVELOPMENT_DPA - sum(r["emaa_assigned"] for r in rows)
    amount = max(0.0, old_left) + max(0.0, emaa_left)
    annual_sales = amount / term
    baseline_opex = rows[-1]["opex"]
    contribution = (core["ebit"] + baseline_opex) / core["sales"]
    tax = data["anclas"]["tipo_fiscal_economico"]
    discount_rate = data["anclas"]["wacc_dcf"]
    case = data["escenarios"]["Base"]
    operating = []
    for year in range(1, term + 1):
        scaled_opex = baseline_opex * ((1 - flex) + flex * annual_sales / core["sales"])
        ebit = annual_sales * contribution - scaled_opex
        nopat = ebit - tax * max(0.0, ebit)
        net_reinvestment = annual_sales * (case["capex_ratio"] - case["da_ratio"])
        fcff = nopat - net_reinvestment
        operating.append({"fy": 2031 + year, "sales": annual_sales,
                          "ebit": ebit, "nopat": nopat, "net_reinvestment": net_reinvestment,
                          "fcff": fcff, "pv_at_end_fy2031": fcff / (1 + discount_rate) ** year})
    return {"remaining_old_core": old_left, "remaining_initial_emaa": emaa_left,
            "years": term, "opex_flex": flex, "rows": operating,
            "pv_at_end_fy2031": sum(r["pv_at_end_fy2031"] for r in operating)}




def _simular(label='Base',*,mode='observado',asr=0,asr_week=18,asr_net=False,sbc=1.,delay=0,early=0,
         leak=0,season=1.,reserve=500.,cash=2025.133,exol_default=0.,tra=0.,shift_week=1,stock_factor=1.,
         vol=0.,margin=0.,cost=0.,discount=.146,capex_delta=0.,q1=815.,guide_ebitda=115.,price=P,
         mult=None,orders=0.,write=False,award_ret=0.,slower=False,risk_extra=.0075,exol=1450.2,equity_reserve=25.,growth=.03):
    arr=deepcopy(CASES[label])
    risk=.015 if label=='Bear' else risk_extra
    benchmark=SECTOR[dict(Bear='presion',Base='central',Bull='expansion')[label]]
    if mult is None:mult=benchmark
    if not 0<=sbc<=1 or not 0<=leak<=1 or discount<=growth or not 0<=exol_default<=1 or shift_week not in (1,14):raise ValueError()
    prev_sales=2804.909
    start=START
    payable=H[-1]['proveedor_neto'];contract=H[-1]['cliente_neto']
    ex=exol
    week=0;shares=A;ledger=[];qtr=[];lowest=cash;low_date=start
    timing=[0.]*262;prep=[0.]*262
    # Retener cobros o adelantar pagos durante un trimestre y revertir exactamente.
    shift(timing,shift_week,range(13),delay);shift(timing,shift_week+13,range(13),-delay)
    shift(prep,shift_week,range(13),early);shift(prep,shift_week+13,range(13),-early)
    assert abs(sum(prep))+abs(sum(timing))<1e-8
    for i,r in enumerate(arr):
        initial_week=week
        before=cash;dfy=0.;cfy=0.;calls=0.;fmin=cash
        sdelta=vol+orders*i+(min(3568.,q1*2804.909/629.985)-3568 if i==0 else 0)
        if slower and i==0:sdelta=2618.237-r['systems']
        r['sales']+=sdelta;r['systems']+=sdelta
        r['gross']+=.2145*sdelta+margin*r['sales'];r['opex']+=cost+(115.-guide_ebitda if not i else 0.)
        sales=r['sales'];op=r['opex'];cogs=sales-r['gross']
        ebit=r['gross']-op;tax=max(0.,ebit)*.25;da=sales*.015;capex=(.034+capex_delta)*sales
        wc=.02*max(0.,sales-prev_sales)
        econ=ebit-tax+da-capex-wc
        # Solo RSU/PSU. No revierte ESPP, ni la pequeña diferencia de alcance con el CFO publicado.
        award=176.395*(op+cogs)/(2184.875+519.808)*sbc
        units=(5.836009+.050384)*award/176.395*stock_factor
        if not i:units=max(.703815,units)
        lease=[9.390,5.590,5.473,5.652,1.447][i]
        vendor=[1612.613,78.077,78.077,0.,0.][i]
        # Escindir proveedor contractual y renta del coste ya cargado. Resto incluye personal.
        paid=op+cogs-da-award
        assert paid>lease+vendor and sales>0
        level=min(1.,sales/2804.909)
        fincust=H[-1]['cliente_neto']*level*(1.-leak)
        finvend=H[-1]['proveedor_neto']*level
        start_c,start_v=contract,payable
        quarterly=[q1/3568.,*(x[8]/(2804.909-629.985)*(1.-q1/3568.) for x in HIST[2:])] if not i else [x[8]/2804.909 for x in HIST[1:]]
        for j,w in enumerate(quarterly):
            count=14 if i==1 and j==3 else 13
            q=i*4+j; hist=H[j+1]
            ct=start_c+(fincust-start_c)*(j+1)/4+season*hist['cliente_neto_estacional']*level
            vt=start_v+(finvend-start_v)*(j+1)/4+season*hist['proveedor_neto_estacional']*level
            receipts=sales*w+ct-contract-r['exol_sales']*w*exol_default
            purchase=vendor/4
            other=((paid-lease-vendor)*w)+lease/4-(vt-payable)+wc*w
            if not i:other+=(115.-guide_ebitda)*((1. if j==0 else 0.)-w)
            # Anclar pagos de capex en el trimestre de FY26. Ni cash sweep ni préstamo tácito.
            inv=capex*hist['capex']/84.244
            nextcall={'observado':hist['aportacion_exol'],'total':exol/20,
                      'anticipo':exol*(.75 if q==0 else .25/19),'maximo':1450.2 if q==0 else 0.,
                      'cero':0.}[mode]
            call=min(ex,nextcall);ex-=call;calls+=call
            contract,payable=ct,vt
            qopen=cash;qmin=cash;qsum=0; qout=0
            for b in range(count):
                end=start+timedelta(days=7);week+=1
                issue=units/4 if b==count-1 else 0
                shares+=issue
                invest=98. if start<date(2026,10,6)<=end else 0.
                out_asr=asr if week==asr_week else 0.
                cap_call=call if b==4 else 0.
                tax_out=tax/4 if b==count-1 else 0.
                withheld=award_ret*award/4 if b==count-1 else 0.
                if withheld:shares-=issue*award_ret
                payment=purchase/count+prep[week]
                other_out=(other-lease/4)/count+(lease/4 if b==0 else 0.)
                special=tra if week==18 else 0.
                before_collections=cash-payment-other_out-inv/count-tax_out-cap_call-invest-out_asr-special-withheld
                dev=125. if (start<date(2027,1,27)<=end) else 0.
                ordinary=receipts/count-timing[week]
                # Si el devengo de ASR ya forma parte del flujo asignado, reasignar de otros cobros del trimestre a la fecha contractual.
                if q==1 and not asr_net:ordinary-=125./count
                total=ordinary+dev
                close=before_collections+total
                if before_collections<lowest:lowest=before_collections;low_date=end
                qmin=min(qmin,before_collections,close);qsum+=total;qout+=cash-before_collections
                # Cuando el anticipo vence y el flujo neto se vuelve negativo, devolverlo es un pago.
                refund=max(0.,-ordinary)
                before_collections-=refund
                ordinary+=refund; total+=refund; other_out+=refund
                if before_collections<lowest:lowest=before_collections;low_date=end
                if total < -1e-8 or payment < -1e-8:raise ValueError(('timing',label,week,total,payment))
                if write:
                    ledger.append(dict(fy=i+2027,q=j+1,week=week,end=end.isoformat(),opening=cash,
                     suppliers=payment,rest=other_out,capex=inv/count,normalized_tax=tax_out,Exol=cap_call,
                     Cellumation=invest,acceptance=out_asr,TRA=special,withholding=withheld,before=before_collections,
                     ordinary=ordinary,ASR=dev,close=close,shares=shares,pending=ex,buffer=before_collections-reserve))
                cash=close;start=end
            assert end.month==(12,3,6,9)[j] and (end+timedelta(days=7)).month!=end.month
            fmin=min(fmin,qmin);cfy+=qsum;dfy+=qout
            qtr.append(dict(fy=i+2027,q=j+1,end=end.isoformat(),opening=qopen,receipts=qsum,payments=qout,
                            low=qmin,close=cash,unfunded=max(0,reserve-qmin),pending=ex,units=shares))
        prev_sales=sales
        delta=contract-start_c+payable-start_v
        other_cash=-(98. if not i else 0.)-(asr if initial_week<asr_week<=week else 0.)+((125.*asr_net-tra) if not i else 0.)
        money=econ+award+delta-r['exol_sales']*exol_default
        assert abs(cash-before-(money-calls+other_cash-award_ret*award))<1e-7,(cash,before,money,calls,other_cash)
        r.update(ebit=ebit,margin=ebit/sales,nopat=ebit-tax,tax=tax,da=da,capex=capex,wc=wc,
                 reinvestment=capex-da+wc,fcff=econ,normalized=ebit-tax-wc,award=award,cashFCF=money,
                 cfo=money+capex,advanceChange=delta,vendor=vendor,lease=lease,receipts=cfy,payments=dfy,
                 opening=before,minimum=fmin,closing=cash,Exol=calls,pending=ex,issued=units,units=shares)
    assert week==261 and start==EXIT
    # La salida con continuidad requiere cubrir todos los pagos y la reserva en cada semana.
    need=max(0.,reserve-lowest)
    feasible=need<1e-8 and lowest>=0.
    core=r['sales']-r['exol_sales']; ratio=mult*.07/(.07+risk)
    bridge=cash-reserve-ex-equity_reserve
    valuation=core*ratio
    def mark(ev):
        if not feasible or ev is None or ev+bridge<=0:return None
        raw=(ev+bridge)/shares
        return raw if raw<=41.9719 else (ev+bridge+11.434360*41.9719)/(shares+11.434360)
    target=mark(valuation)
    def returns(t):
        if t is None:return None
        return dict(cagr=(t/price)**(1/N)-1,five=(t/price)**.2-1,entries={str(h):t/(1.+h)**N for h in [.1,.15,.2]},
                    entriesFive={str(h):t/(1.+h)**5 for h in [.1,.15,.2]})
    params=deepcopy(D)
    params['anclas'].update(crecimiento_perpetuo=growth,wacc_dcf=discount)
    norm=normalize_core(params,r);f=norm['terminal_fcff']
    dcf=f/(discount-growth) if f>0 else None
    rpv=sum(u['fcff']/(1+discount)**(k+1) for k,u in enumerate(arr))
    return dict(case=label,annual=arr,quarter=qtr,weekly=ledger,minimum=lowest,low_week=low_date.isoformat(),closing=cash,
        gap=need,shortfall=max(0.,-lowest),funded=feasible,external=0.,uncalled=ex,shares=shares,core=core,
        sector=mult,ratio=ratio,implied=valuation/r['sales'],bridge=bridge,ev=valuation,target=target,returns=returns(target),
        par=mark(mult*r['sales']),constant=mark(SECTOR['central']*.07/(.07+risk)*core),
        valuation_dcf=dcf,price_dcf=mark(dcf),fcff_core=f,fcff_required=valuation*(discount-growth),pv_5y=rpv,
        runoff=[runoff_continuity(D,arr,norm,t,flex)['pv_at_end_fy2031'] for t in (3,5,7) for flex in (0.,1.)])
from math import isfinite
import json
from pathlib import Path
CAMPOS='cash reserve availability q1 guide_ebitda vol margin cost discount growth sbc stock_factor profile asr delay early leak plan external_mult external_fcf cohorts exol equity_reserve price mult risk_extra extra_capex'.split()
BASE=dict(zip(CAMPOS,[2025.133,500,1,815,115,0,0,0,0.146,0.03,1,1,0,0,0,0,0,1,10,32.0505,11,1450.2,25,33.23,2.0725113861552384,0.0075,0.005]))
def numero(x):
    return type(x) in (float,int) and isfinite(x)
def evaluar(case='Base',**changes):
    fallo=dict(state='Revisar plan',target=None,returns=None,control=None,official=None)
    if not changes.keys()<=BASE.keys() or case not in ('Bear','Base','Bull','Extra'):return fallo
    p=BASE|changes
    u,v=p.pop('external_mult'),p.pop('external_fcf')
    if not all(map(numero,p.values())):return fallo
    if any(p[k]<0 for k in 'cash reserve growth asr delay early cohorts exol equity_reserve risk_extra extra_capex'.split()):return fallo
    if min(p[k] for k in 'q1 guide_ebitda price mult stock_factor'.split())<=0:return fallo
    if p.pop('plan')!=1 or p['discount']<=p['growth'] or p['growth']>=.17 or p['q1']>=3568 or p['early']>403.15325:return fallo
    if not all(0<=p[k]<=1 for k in ['availability','sbc','leak']) or p['profile'] not in (0,1,2):return fallo
    p['mode']=('observado','total','anticipo')[int(p.pop('profile'))];p['shift_week']=14
    p['cash']*=p.pop('availability')
    cohorts=p.pop('cohorts');extra=p.pop('extra_capex')
    if case!='Base':del p['mult'],p['risk_extra']
    if case=='Extra':p.update(orders=cohorts*2618.237/84,capex_delta=extra)
    try:
        model=_simular('Bull' if case=='Extra' else case,**p)
    except (ValueError,ArithmeticError,AssertionError):return fallo
    if any(y['systems']<=0 or y['opex']<0 or y['award']<0 for y in model['annual']):return fallo
    t=model['target'];control=None
    if model["funded"] and numero(u) and numero(v) and min(u,v)>0 and u*v+model['bridge']>0:control=(u*v+model['bridge'])/model['shares']
    if control and control>41.9719:control=(u*v+model["bridge"]+11.43436*41.9719)/(model["shares"]+11.43436)
    model.update(state='Condicional' if t else ('N/M' if model['funded'] else 'Sin fondos'),control=control,official=None if case=='Extra' else t)
    return model

def verificar():
    def match(a,b):
        if a is None or b is None:assert a==b,(a,b)
        else:assert math.isclose(a,b,abs_tol=1e-7,rel_tol=1e-10),(a,b)
    for k in ('Bear','Base','Bull','Extra'):
        r=evaluar(k)
        wanted=data['extraordinary'] if k=='Extra' else data['cases'][k]
        for field in ('target','price_dcf','core','ratio','minimum','closing','shares','bridge','uncalled','fcff_core'):
            match(r[field],wanted[field])
        for a,b in zip(r['annual'],wanted['annual']):
            for field in ('sales','systems','gross','opex','ebit','fcff','cashFCF','closing','minimum','units'):match(a[field],b[field])
        for j in ('cagr','five'):match(r['returns'][j],wanted['returns'][j])
        for j in ('.1','.15','.2'):match(r['returns']['entries']['0'+j],wanted['returns']['entries']['0'+j])
        if k=='Extra':
            assert r['official'] is None and wanted['official'] is None
            match(evaluar('Extra',cohorts=0,extra_capex=0)['target'],evaluar('Bull')['target'])
        else:
            match(r['target'],data['record'][k.lower()+'Target'])
            match(100*r['returns']['cagr'],data['record'][k.lower()+'Cagr'])
    for row in data['stress']:
        test=_simular(row['case'],**json.loads(row['assumptions']))
        for key in ('minimum','closing','target','price_dcf','shares','gap'):match(test[key],row[key])
    for z in data['reverse']:
        r=evaluar('Bull')
        price=P*(1+z['rate'])**N
        value=price*r['shares']+max(0,price-41.9719)*11.43436-r['bridge']
        match(value/r['ratio'],z['sales'])
    assert evaluar(price=0)['target'] is None and evaluar(reserve=-1)['target'] is None
    assert evaluar(availability=0)['returns'] is None and evaluar('Extra',profile=1,leak=1)['target'] is None
    assert evaluar(mult=0)['target'] is None and evaluar(external_fcf=0)['control'] is None
    print('Verificados 3 escenarios, 126 tensiones y la prueba extraordinaria sin objetivo oficial.')
if __name__=='__main__':
    verificar()
    changes=json.loads(sys.argv[1]) if len(sys.argv)>1 else {}
    for k in ('Bear','Base','Bull','Extra'):
        result=evaluar(k,**changes)
        print(k,result['state'],result['official'],result.get('minimum'),result['returns'] if result['official'] else None)
