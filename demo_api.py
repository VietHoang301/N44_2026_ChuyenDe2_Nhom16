import numpy as np
from time import perf_counter
from ga import Continuous,TSP,ga,simulate
from models import berlin52,local_search,OPTIMUM

def calculate(q):
    def num(k,v,a,b):
        x=int(q.get(k,v))
        if not a<=x<=b:raise ValueError(f'{k}: {a}–{b}')
        return x
    problem=q.get('problem','TSP');method=q.get('method','AGA-R')
    if problem not in ('Benchmark','TSP','WSN') or method not in ('GA','AGA','AGA-R','AGA-R+2opt'):raise ValueError('Invalid problem or algorithm')
    if method=='AGA-R+2opt' and problem!='TSP':raise ValueError('2-opt chỉ dùng cho TSP')
    n=num('n',30,3,60);P=num('P',32,4,64);G=num('G',80,1,160);seed=num('seed',0,0,1000000);r=np.random.default_rng(seed)
    if problem=='WSN':
        rounds=num('rounds',100,1,150)
        if P*G*rounds>250000:raise ValueError('Giảm P, G hoặc số vòng (P × G × vòng ≤ 250.000)')
        bs=(50,180) if q.get('bs','far')=='far' else (50,50);xy=r.uniform(0,100,(n,2));z=simulate(xy,method,seed,rounds=rounds,P=P,G=G,bs=bs);ch,heads=z['first']
        return dict(problem=problem,method=method,xy=xy.tolist(),bs=list(bs),ch=ch.tolist(),heads=heads.tolist(),history=z['alive'].tolist(),energy=z['energy'].tolist(),value=int(z['delivered']),seconds=z['seconds'],frames=[],label='Bản ghi giao thành công')
    name=q.get('function','Rastrigin')
    if name not in ('Sphere','Rastrigin','Ackley','Rosenbrock'):raise ValueError('Invalid benchmark')
    p=Continuous(name,2) if problem=='Benchmark' else (berlin52() if q.get('dataset')=='berlin52' else TSP(r.uniform(0,100,(n,2))))
    frames=[]
    def capture(i,pop,best,val):frames.append(dict(g=i,best=best.tolist(),population=pop.tolist() if problem=='Benchmark' else [],value=float(val)))
    x,v,h,t=ga(p,P,G,'AGA-R' if method=='AGA-R+2opt' else method,seed,callback=capture);checks=0
    if method=='AGA-R+2opt':
        start=perf_counter();x,checks=local_search(p,x);v=float(p.cost(x[None])[0]);t+=perf_counter()-start;frames.append(dict(g=G,best=x.tolist(),population=[],value=v,phase='2-opt'))
    z=dict(problem=problem,method=method,history=h.tolist(),frames=frames,value=v,seconds=t,label='Giá trị mục tiêu tốt nhất',evaluations=P+G*(P-1)+(method=='AGA-R+2opt'),delta_checks=checks)
    if problem=='TSP':
        z['xy']=p.xy.tolist()
        if q.get('dataset')=='berlin52':z['gap']=100*(v-OPTIMUM)/OPTIMUM
    else:
        u=np.linspace(p.lo,p.hi,50);xx,yy=np.meshgrid(u,u);z.update(lo=p.lo,hi=p.hi,surface=p.cost(np.c_[xx.ravel(),yy.ravel()]).reshape(xx.shape).tolist())
    return z
