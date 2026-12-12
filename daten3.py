# Daten für Teil III (Systemoptimierung); nur numpy
import numpy as np, math
H=np.array([[2.,1.],[1.,8.]]); b=np.array([3.,4.])
f=lambda x: 0.5*x@H@x-b@x
g=lambda x: H@x-b
xs=np.linalg.solve(H,b)
def save(n,head,rows):
    with open('daten/'+n,'w') as fh:
        fh.write(' '.join(head)+'\n')
        for r in rows: fh.write(' '.join('%.6g'%v for v in r)+'\n')
x0=np.array([-2.,2.])
# Gradient mit exakter Liniensuche
x=x0.copy(); P=[x.copy()]
for k in range(12):
    s=-g(x); a=(s@s)/(s@H@s); x=x+a*s; P.append(x.copy())
save('so_grad.dat',['x','y'],P)
# CG (Fletcher-Reeves), exakte Liniensuche
x=x0.copy(); P=[x.copy()]; gr=g(x); s=-gr
for k in range(2):
    a=-(gr@s)/(s@H@s); x=x+a*s; P.append(x.copy())
    gn=g(x); beta=(gn@gn)/(gr@gr); s=-gn+beta*s; gr=gn
save('so_cg.dat',['x','y'],P)
save('so_newton.dat',['x','y'],[x0,xs])
# Hoehenlinien als Ellipsen
w,V=np.linalg.eigh(H); rows=[]
for c in [0.3,1,2.5,5,9,15,22]:
    # 0.5 d^T H d = c  (d=x-xs) -> d = V diag(sqrt(2c/w)) (cos,sin)
    for t in np.linspace(0,2*np.pi,90):
        d=V@(np.sqrt(2*c/w)*np.array([math.cos(t),math.sin(t)])); rows.append(xs+d)
    rows.append([float('nan'),float('nan')])
save('so_hoehen.dat',['x','y'],rows)
print('xs',xs,'f*',f(xs),'eig',w,'kond',w[1]/w[0])
print('grad errs',[round(float(np.linalg.norm(p-xs)),5) for p in np.loadtxt('daten/so_grad.dat',skiprows=1)][:8])
print('cg',np.loadtxt('daten/so_cg.dat',skiprows=1))
# Goldener Schnitt auf phi(a)=f(x0+a s0)
s0=-g(x0); phi=lambda a: f(x0+a*s0)
lo,hi=0.0,1.0; r=(math.sqrt(5)-1)/2; c1=hi-r*(hi-lo); c2=lo+r*(hi-lo)
for k in range(5):
    print('gs',k,round(lo,4),round(hi,4))
    if phi(c1)<phi(c2): hi=c2; c2=c1; c1=hi-r*(hi-lo)
    else: lo=c1; c1=c2; c2=lo+r*(hi-lo)
print('a exakt',(s0@s0)/(s0@H@s0),'s0',s0)
