"""Research prototype: kinetic equations, scenario ensembles and search algorithms."""
import numpy as np
from scipy.stats import qmc
from scipy.integrate import solve_ivp

A = np.array([3.92e7, 5.77e5, 5.88e12, .98e10, 5.35e3, 2.15e4])
B = np.array([-6614.83,-4997.98,-9993.96,-7366.64,-3231.18,-4824.87])
NAMES = ['TG','DG','MG','G','E','MeOH']


def scenarios(n=8, seed=42, method='lhs', spread=.1):
    # Illustrative independent uniform distributions, not the article's oil-mixture data.
    if method=='mc': u=np.random.default_rng(seed).random((n,2))
    elif method=='lhs': u=qmc.LatinHypercube(2,seed=seed).random(n)
    elif method=='sobol':
        u=qmc.Sobol(2,scramble=True,seed=seed).random_base2(int(np.ceil(np.log2(n))))[:n]
    else: raise ValueError('unknown scenario method')
    return 1+spread*(2*u-1)


def rhs(y,k):
    tg,dg,mg,g,e,m=np.moveaxis(y,-1,0)
    a,b,c,d,f,h=np.moveaxis(k,-1,0)
    r1=a*tg*m-b*dg*e; r2=c*dg*m-d*mg*e; r3=f*mg*m-h*g*e
    return np.stack([-r1,r1-r2,r2-r3,r3,r1+r2+r3,-r1-r2-r3],axis=-1)


def biodiesel(profiles, sc, duration=100., step=.25, history=False):
    profiles=np.atleast_2d(np.asarray(profiles,float)); sc=np.asarray(sc,float)
    if profiles.shape[1]!=6 or not np.isfinite(profiles).all() or np.any((profiles<315)|(profiles>335)):
        raise ValueError('six temperature nodes in [315,335] required')
    p,n=len(profiles),len(sc); y=np.zeros((p,n,6)); y[:,:,0]=.3226*sc[:,0]; y[:,:,5]=6*y[:,:,0]
    nstep=int(np.ceil(duration/step)); dt=duration/nstep
    ts=np.linspace(0,duration,nstep+1); grid=np.linspace(0,duration,6)
    temp=np.array([np.interp(ts,grid,row) for row in profiles]); q=sc[:,1][None,:,None]
    k=A[None,None,None,:]*np.exp(B[None,None,None,:]/temp[:,:,None,None])*q[:,None,:,:]
    # Evaluate midpoint Arrhenius constants at interpolated temperature.
    mid=(temp[:,:-1]+temp[:,1:])/2
    km=A[None,None,None,:]*np.exp(B[None,None,None,:]/mid[:,:,None,None])*q[:,None,:,:]
    ys=[y.copy()] if history else None
    for j in range(nstep):
        a=rhs(y,k[:,j]); b=rhs(y+dt*a/2,km[:,j]); c=rhs(y+dt*b/2,km[:,j]); d=rhs(y+dt*c,k[:,j+1]); y=y+dt*(a+2*b+2*c+d)/6
        if not np.isfinite(y).all() or y.min() < -1e-7: raise ValueError('integration failed: reduce step')
        if history: ys.append(y.copy())
    out=y[:,:,4]/(3*.3226*sc[:,0][None,:]);
    return (out,ts,np.array(ys),temp) if history else out


def score(profiles,sc,duration,weight=.15):
    y=biodiesel(profiles,sc,duration)
    # Normalized yield objective; illustrative penalty, not identical to manuscript.
    rate=np.diff(profiles,axis=1)/(duration/5)
    penalty=.1*np.sum(np.maximum(rate-.6,0)**2+np.maximum(-.2-rate,0)**2,axis=1)
    return y.mean(1)-weight*y.std(1)-penalty


def optimize(method,sc,duration=100,weight=.15,pop=12,iters=12,seed=42):
    rng=np.random.default_rng(seed); x=rng.uniform(315,335,(pop,5)); x[0]=323
    v=np.zeros_like(x); pb=x.copy(); pv=np.full(pop,-np.inf); best=None; bestval=-np.inf; hist=[]
    def evaluate(a): return score(np.column_stack([np.full(len(a),320.6),a]),sc,duration,weight)
    for i in range(iters+1):
        f=evaluate(x); j=int(f.argmax())
        if f[j]>bestval: bestval=float(f[j]); best=x[j].copy()
        upd=f>pv; pb[upd]=x[upd]; pv[upd]=f[upd]; hist.append(bestval)
        if i==iters: break
        if method=='pso' or (method=='hybrid' and i%2==0):
            v=.72*v+1.4*rng.random(x.shape)*(pb-x)+1.4*rng.random(x.shape)*(best-x)
            x=np.clip(x+np.clip(v,-4,4),315,335)
        elif method in ('ga','hybrid'):
            # Tournament, arithmetic crossover, Gaussian mutation, elitism.
            idx=rng.integers(0,pop,(pop-1,2,3)); winners=np.take_along_axis(idx,np.argmax(f[idx],axis=2)[...,None],axis=2)[...,0]
            a,b=x[winners[:,0]],x[winners[:,1]]; w=rng.random(a.shape)
            kids=w*a+(1-w)*b+rng.normal(0,1.5,a.shape)*(rng.random(a.shape)<.25)
            x=np.vstack([best,np.clip(kids,315,335)]); v=np.zeros_like(x); pb=x.copy(); pv=np.full(pop,-np.inf)
        else: raise ValueError('unknown optimizer')
    return np.r_[320.6,best],hist,pop*(iters+1)

# Preliminary oligomerization model adapted from Oligomer_exp_1.py; not validated.
OA=np.array([61.357,8.9534,7.7916,1.1693,.11922,.12041,.019308,41.556,.03662,.04547,.09950,.05132])
OE=np.array([19600,26300,25900,23800,27500,12700,24700,19400,11500,27900,20400,13800])
S=np.array([[-2,-2,-2,0,0,0,-1,-1,-1],[1,0,0,-1,-1,0,-1,0,0],[0,1,0,1,0,-1,0,-1,0],[0,0,1,0,1,1,0,0,-1],[0,0,0,0,0,0,1,1,1],[-1,-1,-1,0,0,0,-1,-1,-1]],float)

def oligomer(T=320.,duration=2.5):
    # Integrate relative amounts directly; derive total amount and molar fractions.
    k=(.1*.911/1.1)*OA*np.exp(OE/(1.98728*(273.2+100))*(1-(273.2+100)/T))
    a,b,c,d,e,f,g,h,i,j,l,m=k
    def fun(t,z):
        z1,z2,z3,z4=z[:4]
        return S[:5]@np.array([a*z1*z1-j*z2,b*z1*z1-l*z3,c*z1*z1,d*z2-m*z3,e*z2,f*z3,g*z1*z2,h*z1*z3,i*z1*z4])
    sol=solve_ivp(fun,(0,duration),[1,0,0,0,0],t_eval=np.linspace(0,duration,101),method='BDF',rtol=1e-9,atol=1e-11)
    if not sol.success or not np.isfinite(sol.y).all() or sol.y.min() < -1e-7: raise ValueError('integration failed')
    N=sol.y.sum(0)
    return sol.t,np.column_stack([sol.y.T/N[:,None],N])
