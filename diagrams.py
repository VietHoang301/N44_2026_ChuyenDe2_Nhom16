"""Generate reproducible, orthogonal diagrams (SVG and high-resolution PNG).
Flowcharts for the implemented algorithms.
"""
from pathlib import Path
from xml.sax.saxutils import escape
try:
    import cairosvg
except (ImportError, OSError):
    cairosvg = None
D=Path(__file__).parent/'diagrams';D.mkdir(exist_ok=True)
COL={'terminal':('#E2E7E1','#394C44'),'io':('#F7F4ED','#4C514B'),'process':('#FFFFFF','#515956'),'decision':('#EEE9DB','#7C6947'),'sub':('#E6ECE7','#394C44'),'arch':('#F1F3EF','#515956')}
class Chart:
    def __init__(self,w,h):
        self.w,self.h=w,h; self.edges=[];self.nodes=[]
    def box(self,x,y,w,h,label,kind='process',fs=25):
        a,b=x-w/2,y-h/2; f,s=COL[kind]; st=f'fill="{f}" stroke="{s}" stroke-width="2.3"'
        if kind=='decision': shape=f'<polygon points="{x},{b} {a+w},{y} {x},{b+h} {a},{y}" {st}/>'
        elif kind=='io': shape=f'<polygon points="{a+27},{b} {a+w},{b} {a+w-27},{b+h} {a},{b+h}" {st}/>'
        else:
            shape=f'<rect x="{a}" y="{b}" width="{w}" height="{h}" rx="{h/2 if kind=="terminal" else 0}" {st}/>'
            if kind=='sub': shape+=f'<path d="M{a+15} {b} V{b+h} M{a+w-15} {b} V{b+h}" stroke="{s}" stroke-width="2.3" fill="none"/>'
        lines=label.split('\n'); text=''.join(f'<text x="{x}" y="{y+(i-(len(lines)-1)/2)*fs*1.2+fs*.34}" font-size="{fs}" text-anchor="middle">{escape(t)}</text>' for i,t in enumerate(lines))
        self.nodes.append(shape+text)
        return (x,y,w,h)
    def arrow(self,*pts,label=None,at=None,head=True):
        assert all(a[0]==b[0] or a[1]==b[1] for a,b in zip(pts,pts[1:])),pts
        self.edges.append('<polyline points="'+' '.join(f'{x},{y}' for x,y in pts)+'" fill="none" stroke="#414642" stroke-width="2.7" stroke-linejoin="miter" '+('marker-end="url(#arrow)"' if head else '')+'/>')
        if label:
            x,y=at;self.edges.append(f'<text x="{x}" y="{y}" font-size="22" font-weight="bold" text-anchor="middle">{escape(label)}</text>')
    def down(self,a,b,label=None):
        assert a[0]==b[0];self.arrow((a[0],a[1]+a[3]/2),(b[0],b[1]-b[3]/2),label=label,at=(a[0]+68,(a[1]+a[3]/2+b[1]-b[3]/2)/2+3) if label else None)
    def seq(self,*boxes):
        for a,b in zip(boxes,boxes[1:]): self.down(a,b)
    def save(self,name):
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.w} {self.h}" width="{self.w}" height="{self.h}"><defs><marker id="arrow" markerWidth="6" markerHeight="6" viewBox="0 0 8 8" refX="7" refY="4" orient="auto" markerUnits="strokeWidth"><path d="M0 0 L8 4 L0 8 Z" fill="#414642"/></marker></defs><rect width="100%" height="100%" fill="white"/><g font-family="Liberation Serif, Times New Roman, serif" fill="#222622">'+''.join(self.edges+self.nodes)+'</g></svg>'
        (D/f'{name}.svg').write_text(svg,encoding='utf-8')
        if cairosvg is not None: cairosvg.svg2png(bytestring=svg.encode(),write_to=str(D/f'{name}.png'),scale=2)

def common_branch(c,d,output,end,label='Có'):
    x,y,w,h=d; X,Y,W,H=output
    c.arrow((x+w/2,y),(X,y),(X,Y-H/2),label=label,at=((x+w/2+X)/2,y-12));c.down(output,end)

def engine():
    c=Chart(1000,1200);x=340
    a=c.box(x,38,240,52,'Bắt đầu','terminal');b=c.box(x,115,490,65,'Nhập P, G, pc, pm, seed, phiên bản','io',24)
    i=c.box(x,204,490,70,'Khởi tạo P cá thể; tính chi phí\nLưu nghiệm tốt nhất; t = 0; s = 0','process',23)
    d=c.box(x,330,470,116,'t = G?','decision',28)
    o=c.box(825,400,300,85,'Xuất nghiệm, chi phí,\nlịch sử và thời gian','io',23);z=c.box(825,505,200,53,'Kết thúc','terminal')
    k=c.box(x,445,490,68,'Tính pm cố định hoặc\nthích nghi theo độ đa dạng','process',24)
    s=c.box(x,542,490,67,'Chọn lọc tournament (k = 3)');l=c.box(x,630,490,67,'Lai ghép theo kiểu nghiệm (pc)');m=c.box(x,718,490,67,'Đột biến theo kiểu nghiệm (pm)')
    q=c.box(x,841,480,122,'AGA-R và\ns ≥ S?','decision',25);r=c.box(820,841,302,78,'Tái khởi tạo ~20% con;\ns = 0','process',23)
    u=c.box(x,985,490,90,'Đánh giá P − 1 con; giữ 1 elite\nCập nhật nghiệm tốt nhất và lịch sử','process',24);v=c.box(x,1090,490,60,'t = t + 1')
    c.seq(a,b,i,d);common_branch(c,d,o,z);c.down(d,k,'Không');c.seq(k,s,l,m,q);c.down(q,u,'Không');c.arrow((580,841),(669,841),label='Có',at=(624,827));c.arrow((820,880),(820,934),(340,934),head=False);c.down(u,v);c.arrow((340,1120),(340,1153),(37,1153),(37,330),(105,330));c.save('engine')

def problems(name):
    c=Chart(1060,980);x=355
    bench=name=='benchmark';a=c.box(x,36,235,50,'Bắt đầu','terminal')
    b=c.box(x,104,510,64,'Nhập hàm f, số chiều, miền nghiệm' if bench else 'Nhập tọa độ các thành phố','io',24)
    i=c.box(x,185,510,72,'Sinh P vector số thực; tính f(x)\nLưu nghiệm tốt nhất; t = 0' if bench else 'Tính ma trận khoảng cách; sinh P hoán vị\nTính độ dài chu trình; lưu elite; t = 0','process',23)
    d=c.box(x,298,460,106,'t = G?','decision',28)
    o=c.box(858,367,345,78,'Xuất x tốt nhất, f(x)\nvà đồ thị hội tụ' if bench else 'Xuất lộ trình tốt nhất,\nđộ dài và hội tụ','io',24);z=c.box(858,464,200,50,'Kết thúc','terminal')
    k=c.box(x,405,510,70,'Tính pm; chọn lọc tournament');l=c.box(x,495,510,64,'Lai ghép số thực; giới hạn miền' if bench else 'Lai ghép OX, bảo toàn hoán vị')
    m=c.box(x,585,510,66,'Đột biến Gaussian một tọa độ; clip' if bench else 'Đột biến đảo đoạn (inversion)','process',24)
    r=c.box(x,685,510,70,'Tái khởi tạo nếu AGA-R đình trệ','sub',24)
    u=c.box(x,791,510,85,'Đánh giá con; giữ elite\nCập nhật nghiệm tốt nhất và lịch sử','process',24);v=c.box(x,894,510,60,'t = t + 1')
    c.seq(a,b,i,d);common_branch(c,d,o,z);c.down(d,k,'Không');c.seq(k,l,m,r,u,v);c.arrow((355,924),(355,949),(42,949),(42,298),(125,298));c.save(name)

def wsn():
    c=Chart(1060,980);x=355
    a=c.box(x,36,235,50,'Bắt đầu','terminal');b=c.box(x,106,520,68,'Nhập vị trí nút, pin, BS, R vòng;\nP, G và phiên bản GA','io',23)
    i=c.box(x,191,520,70,'Khởi tạo năng lượng, bộ đếm; r = 0');d=c.box(x,310,490,118,'Còn nút sống\nvà r < R?','decision',25)
    o=c.box(855,384,350,84,'Xuất FND/HND/LND,\nnăng lượng, dữ liệu giao','io',23);z=c.box(855,491,200,50,'Kết thúc','terminal')
    k=c.box(x,426,520,70,'Lọc nút sống; xác định K;\ntạo mô hình chi phí','process',24)
    l=c.box(x,530,520,84,'GA Engine: tối ưu tập K trưởng cụm\nHàm chi phí suy giảm năng lượng','sub',23)
    m=c.box(x,631,520,68,'Gán nút vào CH gần nhất;\ntính chi phí TX/RX/tổng hợp','process',23)
    r=c.box(x,735,520,90,'Kiểm tra đủ năng lượng; đếm dữ liệu giao\nTrừ năng lượng, cập nhật lịch sử','process',23)
    v=c.box(x,843,520,62,'r = r + 1')
    c.seq(a,b,i,d);common_branch(c,d,o,z,'Không');c.down(d,k,'Có');c.seq(k,l,m,r,v);c.arrow((355,874),(355,924),(38,924),(38,310),(110,310));c.save('wsn')

def architecture():
    c=Chart(920,950);x=460
    a=c.box(x,64,500,78,'Cấu hình và dữ liệu đầu vào','io',29)
    xs=[162,460,758];bs=[c.box(X,230,274,118,t,'arch',26) for X,t in zip(xs,['Benchmark\nVector số thực','TSP\nHoán vị','WSN\nTập K nút'])]
    c.arrow((460,103),(460,141),head=False)
    c.arrow((162,141),(758,141),head=False)
    for X in xs:c.arrow((X,141),(X,171))
    e=c.box(x,410,750,122,'GA Engine\nTournament • lai ghép • đột biến • elite','sub',30)
    for X in xs:c.arrow((X,289),(X,321),head=False)
    c.arrow((162,321),(758,321),head=False)
    c.arrow((460,321),(460,349))
    f=c.box(x,567,750,91,'GA  |  AGA  |  AGA-R','arch',30);g=c.box(x,712,750,95,'Module thực nghiệm và đánh giá\nSeed, tham chiếu, chỉ số và thống kê','arch',29);o=c.box(x,868,750,95,'Nghiệm tốt nhất • CSV • biểu đồ\nChi phí và thời gian thực thi','io',29);c.seq(e,f,g,o);c.save('architecture')

def hybrid():
    c=Chart(1000,920);x=350
    a=c.box(x,42,230,52,'Bắt đầu','terminal');b=c.box(x,130,500,72,'Nhận chu trình từ AGA-R;\nđặt số lần kiểm tra = 0','io',24)
    d=c.box(x,255,470,120,'Còn cặp cạnh và\nchưa hết ngân sách?','decision',25)
    k=c.box(x,374,500,70,'Tính chênh lệch độ dài Δ');q=c.box(x,500,420,110,'Δ < 0?','decision',26)
    u=c.box(x,638,500,76,'Đảo đoạn; bắt đầu quét lại');v=c.box(820,500,260,72,'Xét cặp cạnh tiếp theo','process',23)
    o=c.box(820,255,260,76,'Xuất chu trình,\nsố lần kiểm tra','io',23);z=c.box(820,365,190,50,'Kết thúc','terminal')
    c.seq(a,b,d);c.arrow((585,255),(690,255),label='Không',at=(640,240));c.down(o,z);c.down(d,k,'Có');c.down(k,q);c.down(q,u,'Có');c.arrow((560,500),(690,500),label='Không',at=(625,485));c.arrow((820,536),(820,800),(350,800),head=False);c.arrow((350,676),(350,800),(45,800),(45,255),(115,255));c.save('hybrid')

if __name__=='__main__':
    engine();problems('benchmark');problems('tsp');wsn();architecture();hybrid()
