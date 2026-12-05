#!/usr/bin/env python3
"""Frozen 2024 exploratory test, never a market backtest or a trading signal.

The region was selected using a 2026 image, and historical source publication
and revisions are not verified. Do not describe this as an independent or
point-in-time financial validation, regardless of the resulting scores.
"""
import argparse
import hashlib
import json
import math
import statistics
from pathlib import Path

from sentinel_port_pilot import BBOX, ROI, WIDTH, HEIGHT


def _index(month):
    if not isinstance(month,str) or len(month)!=7 or month[4]!='-':
        raise ValueError('Bad month')
    try:
        y,m=int(month[:4]),int(month[5:])
    except ValueError as exc:
        raise ValueError('Bad month') from exc
    if not 2015<=y<=2100 or not 1<=m<=12:
        raise ValueError('Bad month')
    return y*12+m


def evaluate(satellite, truth):
    if (satellite.get('schema')!='idealab_sentinel_port_research_v1' or
        satellite.get('bbox')!=list(BBOX) or satellite.get('grid')!=[WIDTH,HEIGHT] or
        satellite.get('roi_pixels')!=list(ROI) or satellite.get('trading_signal') is not None or
        satellite.get('historical_availability_verified') is not False):
        raise ValueError('Unrecognized exploratory satellite input')
    if not isinstance(truth,dict) or not isinstance(truth.get('monthly_total_teu'),dict):
        raise ValueError('Invalid official TEU series')
    observed={}
    for row in satellite.get('months',[]):
        month=row.get('month');_index(month)
        if month in observed:
            raise ValueError('Duplicate satellite month')
        value=row.get('measure',{}).get('mean_red_minus_green_scaled')
        if (row.get('measure',{}).get('quality')!='research_only' or
                not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value)):
            observed[month]=None
        else:
            observed[month]=float(value)
    targets={}
    for month,value in truth['monthly_total_teu'].items():
        _index(month)
        if not isinstance(value,(int,float)) or isinstance(value,bool) or not math.isfinite(value) or value<=0:
            raise ValueError('Invalid TEU observation')
        targets[month]=float(value)
    predictions=[]
    for m in (f'2024-{i:02d}' for i in range(1,13)):
        prev='2023'+m[4:]
        if observed.get(m) is None or m not in targets or prev not in targets:
            raise ValueError('Missing fixed 2024 evaluation month')
        # Assume, conservatively, that figures from the immediately preceding
        # month are not yet published. This lag is NOT verified historic PIT.
        train=[k for k in sorted(observed) if observed[k] is not None and k in targets and _index(k)<=_index(m)-2]
        if len(train)<12:
            raise ValueError('Insufficient earlier training data')
        x=[observed[k] for k in train]; y=[targets[k] for k in train]
        mx,my=statistics.mean(x),statistics.mean(y)
        var=sum((v-mx)**2 for v in x)
        if var<=1e-14:
            raise ValueError('Constant training feature')
        slope=sum((a-mx)*(b-my) for a,b in zip(x,y))/var
        predictions.append({'month':m,'actual_teu':targets[m],
            'colour_model_teu':round(my+slope*(observed[m]-mx),2),
            'previous_year_teu':targets[prev],'training_months':len(train)})
    mae=lambda key:round(statistics.mean(abs(r[key]-r['actual_teu']) for r in predictions),2)
    return {'schema':'idealab_sentinel_port_evaluation_v1','test_period':'2024-01/2024-12',
        'months':predictions,'colour_mae_teu':mae('colour_model_teu'),
        'seasonal_mae_teu':mae('previous_year_teu'),'historical_availability_verified':False,
        'roi_selected_with_later_image':True,'independent_holdout':False,
        'container_count':None,'trading_signal':None,'paper_ready':False,
        'limitations':['Small area in one terminal versus whole-port traffic.',
            'Area was selected using an image dated after the test period.',
            'Actual historical satellite availability, data revisions and target release dates are unverified.',
            'An observed colour difference is not a validated container detector or investment return.']}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--satellite',type=Path,required=True);p.add_argument('--truth',type=Path,required=True)
    a=p.parse_args();sat=a.satellite.read_bytes();truth=a.truth.read_bytes()
    result=evaluate(json.loads(sat),json.loads(truth))
    result.update(satellite_sha256=hashlib.sha256(sat).hexdigest(),truth_sha256=hashlib.sha256(truth).hexdigest())
    print(json.dumps(result,sort_keys=True,indent=2,allow_nan=False))

if __name__=='__main__': main()
