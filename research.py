"""Reproducible experiments: 30 independent seeds, two network sizes."""
from pathlib import Path
from time import perf_counter
import argparse
import numpy as np
import pandas as pd
from scipy.stats import wilcoxon
from ga import Continuous,TSP,ga,simulate
from experiment import pso,exact_tsp
from models import berlin52,local_search,OPTIMUM
METHODS=('GA','AGA','AGA-R')
def run(out='results',seeds=30,wsn_seeds=30,G=80,sizes=(30,60)):
    out=Path(out);out.mkdir(parents=True,exist_ok=True);rows=[];hist=[];P=32
    for name in ('Sphere','Rastrigin','Ackley','Rosenbrock','TSP-12','TSP-30','berlin52'):
        tsp=name.startswith('TSP') or name=='berlin52';n=int(name.split('-')[1]) if name.startswith('TSP') else 10
        p=berlin52() if name=='berlin52' else (TSP(np.random.default_rng(2026+n).uniform(0,100,(n,2))) if tsp else Continuous(name,10))
        ref=OPTIMUM if name=='berlin52' else exact_tsp(p) if name=='TSP-12' else np.nan
        for seed in range(seeds):
            for m in METHODS+(() if tsp else ('PSO',)):
                x,v,h,t=pso(p,P,G,seed) if m=='PSO' else ga(p,P,G,m,seed)
                rows.append([name,seed,m,v,t,P+G*(P-1),0,ref]);hist.extend((name,seed,m,i,float(y)) for i,y in enumerate(h))
                if tsp and m=='AGA-R':
                    start=perf_counter();y,k=local_search(p,x);value=float(p.cost(y[None])[0]);rows.append([name,seed,'AGA-R+2opt',value,t+perf_counter()-start,P+G*(P-1)+1,k,ref])
        if tsp:
            start=perf_counter();x=p.nearest();value=float(p.cost(x[None])[0]);t=perf_counter()-start;rows.append([name,-1,'NN',value,t,1,0,ref]);start=perf_counter();y,k=local_search(p,x);rows.append([name,-1,'NN+2opt',float(p.cost(y[None])[0]),t+perf_counter()-start,2,k,ref])
        print(name,flush=True)
    df=pd.DataFrame(rows,columns=['problem','seed','method','cost','seconds','objective_evals','delta_checks','reference']);df['gap_pct']=100*(df.cost-df.reference)/df.reference;df.to_csv(out/'optimization.csv',index=False)
    pd.DataFrame(hist,columns=['problem','seed','method','generation','best']).to_csv(out/'history.csv',index=False)
    df.groupby(['problem','method']).agg(n=('cost','size'),mean=('cost','mean'),std=('cost','std'),best=('cost','min'),median=('cost','median'),seconds=('seconds','mean'),gap_pct=('gap_pct','mean'),delta_checks=('delta_checks','mean')).to_csv(out/'summary.csv')
    tests=[]
    for name,g in df[df.seed>=0].groupby('problem'):
        tab=g.pivot(index='seed',columns='method',values='cost')
        for m in ('AGA','AGA-R','AGA-R+2opt'):
            if m not in tab: continue
            d=tab[m]-tab.GA;pv=1.0 if np.allclose(d,0,atol=1e-12,rtol=0) else wilcoxon(d).pvalue;tests.append([name,m,pv])
    tests=pd.DataFrame(tests,columns=['problem','method','p_raw']);order=tests.p_raw.argsort();adjusted=np.maximum.accumulate(tests.p_raw.iloc[order].to_numpy()*(len(tests)-np.arange(len(tests))));tests.loc[order,'p_holm']=np.minimum(adjusted,1);tests.to_csv(out/'wilcoxon.csv',index=False)
    rows=[];wh=[]
    for n in sizes:
        for bs_name,bs in [('near',(50,50)),('far',(50,180))]:
            for s in range(wsn_seeds):
                xy=np.random.default_rng(8000+s).uniform(0,100,(n,2))
                for m in ('Direct','LEACH-like','Greedy',*METHODS):
                    z=simulate(xy,m,s,bs=bs);rows.append([n,bs_name,s,m,*[z[k] for k in ['FND','HND','LND','delivered','seconds']],z['alive'][-1],z['energy'][-1]])
                    for j in range(151): wh.append((n,bs_name,s,m,j,z['alive'][min(j,len(z['alive'])-1)],z['energy'][min(j,len(z['energy'])-1)]))
            print('WSN',n,bs_name,flush=True)
    w=pd.DataFrame(rows,columns=['nodes','bs','seed','method','FND','HND','LND','delivered','seconds','alive_end','energy_end']);w.to_csv(out/'wsn.csv',index=False)
    w.groupby(['nodes','bs','method']).agg(n=('seed','size'),delivered_mean=('delivered','mean'),delivered_std=('delivered','std'),FND_mean=('FND','mean'),FND_observed=('FND','count'),HND_mean=('HND','mean'),HND_observed=('HND','count'),LND_mean=('LND','mean'),LND_observed=('LND','count'),seconds=('seconds','mean')).to_csv(out/'wsn_summary.csv')
    pd.DataFrame(wh,columns=['nodes','bs','seed','method','round','alive','energy']).to_csv(out/'wsn_history.csv',index=False)
    par=[]
    for kind,vals in [('P',[16,32,64]),('pc',[.6,.9,1]),('pm',[.05,.15,.4])]:
        for v in vals:
            for seed in range(seeds):
                kw=dict(P=32,G=G,seed=seed);kw[kind]=v;_,f,_,t=ga(Continuous('Rastrigin'),**kw);par.append([kind,v,seed,f,t])
    pd.DataFrame(par,columns=['parameter','value','seed','cost','seconds']).to_csv(out/'parameters.csv',index=False)
    from plots import make_plots
    make_plots(out)
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',default='results');a.add_argument('--seeds',type=int,default=30);a.add_argument('--wsn-seeds',type=int,default=30);a.add_argument('--quick',action='store_true');args=a.parse_args();run(args.out,2 if args.quick else args.seeds,1 if args.quick else args.wsn_seeds,G=12 if args.quick else 80,sizes=(30,) if args.quick else (30,60))
