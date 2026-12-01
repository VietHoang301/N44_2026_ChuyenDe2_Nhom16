"""Reproduce the 2-D Rastrigin illustration separately from 10-D statistics."""
import argparse
from pathlib import Path
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ga import Continuous, ga

def run(out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    p=Continuous('Rastrigin',2)
    x,v,h,t=ga(p,32,80,'AGA-R',0)
    grid=np.linspace(p.lo,p.hi,300)
    X,Y=np.meshgrid(grid,grid)
    Z=p.cost(np.c_[X.ravel(),Y.ravel()]).reshape(X.shape)
    fig,ax=plt.subplots(figsize=(6,3.8))
    ax.plot(np.arange(len(h)),h)
    ax.set(xlabel='Generation',ylabel='Best objective',title='Rastrigin 2D: AGA-R')
    ax.grid(alpha=.2);fig.tight_layout();fig.savefig(out/'Rastrigin_2D_convergence.png',dpi=180);plt.close(fig)
    fig,ax=plt.subplots(figsize=(6,4.5))
    c=ax.contourf(X,Y,Z,levels=35,cmap='viridis')
    ax.scatter(*x,marker='*',s=130,c='red',edgecolors='white',label='Best solution')
    ax.set(xlabel='x1',ylabel='x2',title='Rastrigin 2D objective landscape',aspect='equal')
    ax.legend();fig.colorbar(c,ax=ax,label='f(x)');fig.tight_layout();fig.savefig(out/'Rastrigin_2D_landscape.png',dpi=180);plt.close(fig)
    np.savetxt(out/'Rastrigin_2D_history.csv',np.c_[np.arange(len(h)),h],delimiter=',',header='generation,best',comments='')
    print(f'AGA-R: x={x}, f={v:.12g}')
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--out',default='results');run(a.parse_args().out)
