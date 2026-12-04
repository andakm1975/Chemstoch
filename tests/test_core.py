import numpy as np
import pytest
from app.core import biodiesel,scenarios,optimize,oligomer,score

@pytest.mark.parametrize('method',['mc','lhs','sobol'])
def test_scenarios(method):
    s=scenarios(8,42,method,.1)
    assert s.shape==(8,2) and np.all((s>=.9)&(s<=1.1))
    np.testing.assert_array_equal(s,scenarios(8,42,method,.1))

def test_balances_and_step():
    sc=scenarios(4); profile=np.full(6,323.)
    o,t,y,temp=biodiesel(profile,sc,100,history=True)
    assert y.min()>=-1e-8 and np.all((o>=0)&(o<=1))
    np.testing.assert_allclose(y[:,:,:,:4].sum(-1),np.broadcast_to(y[0,:,:,:4].sum(-1),y.shape[:-1]),atol=1e-9)
    np.testing.assert_allclose(y[:,:,:,4]+y[:,:,:,5],np.broadcast_to(y[0,:,:,4]+y[0,:,:,5],y.shape[:-1]),atol=1e-9)
    np.testing.assert_allclose(o,biodiesel(profile,sc,100,step=.125),atol=1e-5)

@pytest.mark.parametrize('method',['pso','ga','hybrid'])
def test_optimizer(method):
    sc=scenarios(4); p,h,n=optimize(method,sc,50,pop=6,iters=3)
    assert p[0]==320.6 and np.all((p>=315)&(p<=335)) and len(h)==4 and n==24
    assert np.all(np.diff(h)>=-1e-12) and np.isclose(score(p[None,:],sc,50)[0],h[-1])

def test_oligomer():
    t,y=oligomer(); assert len(t)==101 and y.min()>=-1e-8
    np.testing.assert_allclose(y[:,:5].sum(1),1,atol=1e-7)
    np.testing.assert_allclose(y[:,5]*(y[:,:5]@np.array([1,2,2,2,3])),1,atol=1e-7)
