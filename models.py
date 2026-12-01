import numpy as np
from ga import TSP
BERLIN = np.array([[565,575],[25,185],[345,750],[945,685],[845,655],[880,660],[25,230],[525,1000],[580,1175],[650,1130],[1605,620],[1220,580],[1465,200],[1530,5],[845,680],[725,370],[145,665],[415,635],[510,875],[560,365],[300,465],[520,585],[480,415],[835,625],[975,580],[1215,245],[1320,315],[1250,400],[660,180],[410,250],[420,555],[575,665],[1150,1160],[700,580],[685,595],[685,610],[770,610],[795,645],[720,635],[760,650],[475,960],[95,260],[875,920],[700,500],[555,815],[830,485],[1170,65],[830,610],[605,625],[595,360],[1340,725],[1740,245]], dtype=float)
OPTIMUM=7542

def berlin52():
    p=TSP(BERLIN)
    p.dist=np.floor(p.dist+.5).astype(np.int64)
    return p

def local_search(p,path,max_checks=100_000):
    path=path.copy(); checks=0; improved=True
    while improved and checks<max_checks:
        improved=False
        for i in range(p.n-1):
            for j in range(i+2,p.n):
                if i==0 and j==p.n-1: continue
                if checks>=max_checks: return path,checks
                a,b,c,d=path[i],path[i+1],path[j],path[(j+1)%p.n];checks+=1
                if p.dist[a,c]+p.dist[b,d]<p.dist[a,b]+p.dist[c,d]-1e-12:
                    path[i+1:j+1]=path[i+1:j+1][::-1];improved=True;break
            if improved: break
    return path,checks
