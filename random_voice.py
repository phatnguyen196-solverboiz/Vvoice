"""Generative speaker search for the Vvoice synthetic family. One artificial carrier per draw."""
from pathlib import Path
import numpy as np
from freevoice import Voices, SR, sf, seed_vector
BASE=Path(__file__).resolve().parent
ANCHORS='ta tb tc td tg th ti tj wa wc'.split()
LINE='Chiều nay tan làm, mình ghé qua chợ mua đồ nấu cơm nha.'
def draw(engine, seed):
    rng=np.random.default_rng(int(seed))
    carrier=ANCHORS[int(rng.integers(len(ANCHORS)))]
    with np.load(BASE/'anchors'/(carrier+'.npz'),allow_pickle=False) as a:
        v=a['encoded'].astype('float64')
        codes=a['codes'].copy()
    radius=np.linalg.norm(v)
    u=v/radius
    shape=rng.uniform(.1,.80)
    noise_seed=int(rng.integers(2**31))
    z=seed_vector(engine,noise_seed,shape).astype('float64')
    d=z-u*(z@u)
    d/=np.linalg.norm(d)
    theta=float(rng.uniform(.37,1.38))
    w=radius*(u*np.cos(theta)+d*np.sin(theta))
    assert abs(np.linalg.norm(w)-radius)<1e-6 and abs(d@u)<1e-6
    meta=dict(seed=int(seed),carrier=carrier,theta=theta,shape=shape,noise_seed=noise_seed)
    return w.astype('float32'),codes,meta

def render(engine,seed,text=LINE,take=0):
    v,c,meta=draw(engine,seed)
    # Fix the decoder across voices, vary only for deliberate alternate takes.
    gen_seed=(1623+int(take)*173)%2**32
    x,_=engine.speak(text,v,gen_seed,ref=c,temp=.705,penalty=1.14)
    return x,v,c,dict(**meta,text=text,take=take,decoder=gen_seed)

def eligible(seed):
    """Cheap prefilter for the UI. It makes no claim about the resulting speech."""
    g=np.random.default_rng(int(seed))
    carrier=ANCHORS[int(g.integers(len(ANCHORS)))]
    g.uniform(.1,.80)
    g.integers(2**31)
    theta=g.uniform(.37,1.38)
    return carrier in {'tb','tg','td','wc','tc'} and .39<=theta<=.78

def select_seed():
    import secrets
    while True:
        n=secrets.randbits(32)
        if eligible(n):return n
