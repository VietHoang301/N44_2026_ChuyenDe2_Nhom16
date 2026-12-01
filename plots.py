from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

def make_plots(out='results'):
    out=Path(out);df=pd.read_csv(out/'optimization.csv');h=pd.read_csv(out/'history.csv');w=pd.read_csv(out/'wsn_history.csv')
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':10,'axes.spines.top':False,'axes.spines.right':False,'axes.grid':True,'grid.alpha':.16})
    def save(fig,name):fig.tight_layout();fig.savefig(out/name,dpi=180);plt.close(fig)
    for name,g in df.groupby('problem'):
        fig,ax=plt.subplots(figsize=(7,3.4));ms=list(g.method.unique());ax.boxplot([g.loc[g.method==m,'cost'] for m in ms]);ax.set_xticks(range(1,len(ms)+1),ms,rotation=15);ax.set(ylabel='Giá trị mục tiêu',title=name);save(fig,f'{name}_boxplot.png')
        fig,ax=plt.subplots(figsize=(7,3.4))
        for m,a in h[h.problem==name].groupby('method'):
            med=a.groupby('generation').best.median();ax.plot(med.index,med,label=m)
        if not (name.startswith('TSP') or name=='berlin52'):ax.set_yscale('symlog',linthresh=1e-7)
        ax.set(xlabel='Thế hệ',ylabel='Trung vị giá trị tốt nhất',title=name);ax.legend();save(fig,f'{name}_convergence.png')
    for (n,bs),g in w.groupby(['nodes','bs']):
        fig,ax=plt.subplots(figsize=(7,3.6))
        for m,a in g.groupby('method'):
            med=a.groupby('round').alive.mean();ax.plot(med.index,med,label=m)
        ax.set(xlabel='Vòng truyền',ylabel='Số nút hoạt động trung bình',title=f'{n} nút · Trạm gốc '+('gần' if bs=='near' else 'xa'));ax.legend(fontsize=8,ncol=2);save(fig,f'wsn_{n}_{bs}.png')
if __name__=='__main__':make_plots()
