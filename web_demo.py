"""Demo web local. python web_demo.py, mở http://127.0.0.1:8502."""
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import urlparse, parse_qs
from io import BytesIO
from base64 import b64encode
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from ga import Continuous, TSP, ga, simulate


def image(fig):
    b=BytesIO(); fig.savefig(b,format='png',dpi=130,bbox_inches='tight'); plt.close(fig)
    return 'data:image/png;base64,'+b64encode(b.getvalue()).decode()


def render(q):
    def get(k,v): return q.get(k,[str(v)])[0]
    def num(k,v,a,b): return max(a,min(b,int(get(k,v))))
    problem=get('problem','TSP'); method=get('method','AGA-R'); name=get('function','Rastrigin')
    if problem not in ('Benchmark','TSP','WSN') or method not in ('GA','AGA','AGA-R') or name not in ('Sphere','Rastrigin','Ackley','Rosenbrock'): raise ValueError('Invalid choice')
    n=num('n',2 if problem=='Benchmark' else 30,2 if problem=='Benchmark' else 5,60); P=num('P',32,8,64); G=num('G',80,2,160); seed=num('seed',0,0,1000000); rounds=num('rounds',100,1,150); far=get('bs','far')=='far'; bs=(50,180) if far else (50,50)
    rng=np.random.default_rng(seed)
    plt.rcParams.update({'font.size':10,'axes.grid':True,'grid.alpha':.2,'axes.spines.top':False,'axes.spines.right':False})
    f,a=plt.subplots(figsize=(5.6,3.3)); g,b=plt.subplots(figsize=(5.6,3.3))
    if problem=='WSN':
        xy=rng.uniform(0,100,(n,2)); z=simulate(xy,method,seed,rounds=rounds,P=P,G=G,bs=bs); ch,heads=z['first']
        a.step(range(len(z['alive'])),z['alive'],where='post');a.set(title='Tuổi thọ mạng',xlabel='Vòng truyền',ylabel='Số nút sống')
        for i,j in enumerate(heads):
            if i!=j:b.plot(*xy[[i,j]].T,color='#8ba7bc',lw=.8)
        for j in ch:b.plot([xy[j,0],bs[0]],[xy[j,1],bs[1]],'--',color='#c27c28')
        b.scatter(*xy.T,s=24,label='Nút');b.scatter(*xy[ch].T,marker='s',s=65,label='CH');b.scatter(*bs,marker='*',s=140,label='BS');b.legend();b.set(title='Phân cụm vòng đầu',xlabel='x (m)',ylabel='y (m)')
        metrics=[('Bản ghi giao thành công',z['delivered']),('Nút sống cuối kỳ',z['alive'][-1]),('Thời gian',f"{z['seconds']:.3f} s")]
    else:
        p=Continuous(name,n) if problem=='Benchmark' else TSP(rng.uniform(0,100,(n,2)))
        x,v,h,t=ga(p,P,G,method,seed);a.plot(h);a.set(title='Hội tụ best-so-far',xlabel='Thế hệ',ylabel='Chi phí tốt nhất')
        if problem=='TSP':b.plot(*p.xy[np.r_[x,x[0]]].T,'o-',markersize=4);b.set(title='Chu trình tốt nhất tìm được',xlabel='x',ylabel='y');b.set_aspect('equal',adjustable='datalim')
        elif n==2:
            u=np.linspace(p.lo,p.hi,160);xx,yy=np.meshgrid(u,u);zz=p.cost(np.c_[xx.ravel(),yy.ravel()]).reshape(xx.shape);b.contourf(xx,yy,zz,levels=25,cmap='viridis');b.scatter(*x,marker='*',s=140,color='red',edgecolors='white');b.set(title=f'Bề mặt {name}',xlabel='x₁',ylabel='x₂')
        else:b.bar(range(1,n+1),x);b.set(title='Vector nghiệm',xlabel='Tọa độ',ylabel='Giá trị')
        metrics=[('Chi phí tốt nhất',f'{v:.6g}'),('Số đánh giá',P+G*(P-1)),('Thời gian',f'{t:.3f} s')]
    def sel(k,vs,v):return f'<select name="{k}">'+''.join(f'<option {"selected" if w==v else ""}>{w}</option>' for w in vs)+'</select>'
    def inp(k,v):return f'<input type="number" name="{k}" value="{v}" required>'
    fields=[('Bài toán',sel('problem',['Benchmark','TSP','WSN'],problem)),('Thuật toán',sel('method',['GA','AGA','AGA-R'],method)),('Hàm benchmark',sel('function',['Sphere','Rastrigin','Ackley','Rosenbrock'],name)),('Số chiều / điểm / nút',inp('n',n)),('Quần thể P',inp('P',P)),('Thế hệ G',inp('G',G)),('Seed',inp('seed',seed)),('Vòng WSN',inp('rounds',rounds)),('Vị trí BS',sel('bs',['near','far'],'far' if far else 'near'))]
    controls=''.join(f'<label>{l}{c}</label>' for l,c in fields);cards=''.join(f'<div class="metric"><small>{l}</small><strong>{v}</strong></div>' for l,v in metrics)
    return f'''<!doctype html><html lang="vi"><meta charset="utf-8"><title>GA Optimization Studio</title><style>
*{{box-sizing:border-box}}body{{margin:0;background:#f5f7fa;color:#19334a;font:16px Arial,sans-serif}}header{{padding:22px 32px;background:#12354c;color:white}}h1{{font-size:28px;margin:0 0 6px}}header p{{margin:0;color:#dbe7ef}}main{{display:grid;grid-template-columns:235px 1fr;gap:20px;padding:20px 28px}}aside,.panel,.metric{{background:white;border:1px solid #dce4eb;border-radius:8px;padding:14px}}label{{display:block;font-size:13px;font-weight:bold;margin-bottom:8px}}input,select{{display:block;width:100%;padding:5px;border:1px solid #b8c7d3;border-radius:4px;margin-top:4px;color:#19334a;background:white}}button{{width:100%;padding:10px;color:white;background:#146a95;border:0;border-radius:4px;font-weight:bold}}h2{{margin:0 0 14px;font-size:22px}}.metrics,.plots{{display:grid;gap:12px;grid-template-columns:repeat(3,1fr)}}.plots{{grid-template-columns:1fr 1fr;margin-top:16px}}.metric strong{{display:block;font-size:26px;margin-top:8px}}small{{color:#527086}}img{{width:100%}}.note{{font-size:13px;color:#527086;line-height:1.5}}@media(max-width:800px){{main{{grid-template-columns:1fr}}.plots{{grid-template-columns:1fr}}}}</style><header><h1>GA Optimization Studio</h1><p>Chuyên đề 2 · Mô phỏng và đánh giá thuật toán di truyền</p></header><main><aside><form>{controls}<button>Chạy tối ưu</button></form></aside><section><h2>{problem} · {method}</h2><div class="metrics">{cards}</div><div class="plots"><div class="panel"><img src="{image(f)}"></div><div class="panel"><img src="{image(g)}"></div></div><p class="note">Kết quả tính trực tiếp bằng ga.py; seed={seed}, P={P}, G={G}. Dữ liệu tổng hợp; WSN là mô phỏng năng lượng lý tưởng.</p></section></main></html>'''

class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        if urlparse(self.path).path!='/':self.send_error(404);return
        try:body=render(parse_qs(urlparse(self.path).query)).encode()
        except (ValueError,OverflowError):self.send_error(400,'Invalid configuration');return
        self.send_response(200);self.send_header('Content-Type','text/html; charset=utf-8');self.send_header('Content-Length',str(len(body)));self.end_headers();self.wfile.write(body)

if __name__=='__main__':
    print('Demo: http://127.0.0.1:8502',flush=True);HTTPServer(('127.0.0.1',8502),Handler).serve_forever()
