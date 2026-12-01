import numpy as np
import matplotlib.pyplot as plt
import streamlit as st
from ga import Continuous, TSP, ga, simulate

st.set_page_config(page_title='GA Optimization', layout='wide')
st.title('GA Optimization Studio')
problem = st.sidebar.selectbox('Bài toán', ['Benchmark', 'TSP', 'WSN'])
method = st.sidebar.selectbox('Thuật toán', ['GA', 'AGA', 'AGA-R'])
seed = st.sidebar.number_input('Seed', min_value=0, value=0)
P = st.sidebar.slider('Quần thể', 12, 64, 32, 4)
G = st.sidebar.slider('Thế hệ', 6, 160, 80)
if problem == 'Benchmark':
    name = st.selectbox('Hàm mục tiêu', ['Sphere','Rastrigin','Ackley','Rosenbrock'])
    n = st.slider('Số chiều', 2, 30, 10)
elif problem == 'TSP':
    n = st.slider('Số địa điểm', 5, 60, 30)
else:
    n = st.slider('Số nút', 10, 80, 30)
    bs = (50,180) if st.checkbox('Trạm gốc ở xa') else (50,50)
    rounds = st.slider('Số vòng', 10, 200, 150)
if st.button('Chạy mô phỏng'):
    fig, ax = plt.subplots()
    if problem == 'WSN':
        xy = np.random.default_rng(seed).uniform(0,100,(n,2))
        z = simulate(xy,method,int(seed),rounds=rounds,P=P,G=G,bs=bs)
        ax.plot(z['alive']);ax.set(xlabel='Round',ylabel='Alive nodes')
        st.metric('Bản ghi nguồn được giao',z['delivered'])
        st.pyplot(fig)
        fig,ax=plt.subplots();ch,heads=z['first'];ax.scatter(*xy.T);ax.scatter(*xy[ch].T,marker='s');ax.scatter(*bs,marker='*')
        for i,j in enumerate(heads):
            if i!=j:ax.plot(*xy[[i,j]].T,alpha=.3)
        for j in ch:ax.plot([xy[j,0],bs[0]],[xy[j,1],bs[1]],'--')
        st.pyplot(fig)
    else:
        p=Continuous(name,n) if problem=='Benchmark' else TSP(np.random.default_rng(seed).uniform(0,100,(n,2)))
        x,v,h,t=ga(p,P,G,method,int(seed));st.metric('Hàm mục tiêu tốt nhất',f'{v:.6g}');st.caption(f'{t:.3f} s; {P+G*(P-1)} evaluations')
        ax.plot(h);ax.set(xlabel='Generation',ylabel='Best objective');st.pyplot(fig)
        if problem=='TSP':
            fig,ax=plt.subplots();ax.plot(*p.xy[np.r_[x,x[0]]].T,'o-');st.pyplot(fig)
