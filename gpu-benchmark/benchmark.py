# ChemStoch — CPU / single GPU / two GPUs benchmark
# RSF project No. 25-21-00741; illustrative biodiesel kinetic model.
import json, time, statistics, platform
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import numpy as np
import torch
from scipy.stats import qmc

A = np.array([3.92e7, 5.77e5, 5.88e12, .98e10, 5.35e3, 2.15e4])
B = np.array([-6614.83, -4997.98, -9993.96, -7366.64, -3231.18, -4824.87])
PROFILE = np.array([320.6, 323., 326., 329., 331., 330.])
DT, STEPS = .25, 400
SIZES = [512, 10000, 50000]
REPEATS = 3
T = np.interp(np.linspace(0, 100, STEPS+1), np.linspace(0, 100, 6), PROFILE)
KN = A * np.exp(B / T[:, None])
KM = A * np.exp(B / ((T[:-1]+T[1:])/2)[:, None])

@torch.inference_mode()
def simulate(sc, device):
    s = torch.as_tensor(sc, dtype=torch.float64, device=device)
    y = torch.zeros((len(sc),6), dtype=torch.float64, device=device)
    y[:,0] = .3226*s[:,0]
    y[:,5] = 6*y[:,0]
    kn = torch.as_tensor(KN, device=device)
    km = torch.as_tensor(KM, device=device)
    q = s[:,1,None]
    def rhs(z, k):
        tg,dg,mg,g,e,m = z.unbind(-1)
        a,b,c,d,f,h = (k*q).unbind(-1)
        r1 = a*tg*m-b*dg*e
        r2 = c*dg*m-d*mg*e
        r3 = f*mg*m-h*g*e
        return torch.stack((-r1,r1-r2,r2-r3,r3,r1+r2+r3,-r1-r2-r3),-1)
    for i in range(STEPS):
        a = rhs(y,kn[i]); b = rhs(y+DT*a/2,km[i])
        c = rhs(y+DT*b/2,km[i]); d = rhs(y+DT*c,kn[i+1])
        y = y+DT*(a+2*b+2*c+d)/6
    if not torch.isfinite(y).all().item() or y.min().item() < -1e-7:
        raise RuntimeError('Invalid concentration')
    bal = (y[:,:4].sum(-1)-.3226*s[:,0]).abs().max().item()
    return (y[:,4]/(3*.3226*s[:,0])).cpu().numpy(), bal

def run_benchmark(sizes=SIZES, repeats=REPEATS, require_gpu=True, output='/kaggle/working/chemstoch_gpu_benchmark.json'):
    torch.set_num_threads(1)
    ng = torch.cuda.device_count()
    if require_gpu and ng < 2:
        raise RuntimeError('Two CUDA devices required; select GPU T4 x2 in Kaggle.')
    rows = []
    print(f'PyTorch {torch.__version__}; CUDA {torch.version.cuda}; GPU count {ng}', flush=True)
    with ThreadPoolExecutor(max_workers=2) as pool:
        def dual(sc):
            x, z = np.array_split(sc, 2)
            f0 = pool.submit(simulate, x, 'cuda:0')
            f1 = pool.submit(simulate, z, 'cuda:1')
            y0,b0 = f0.result(); y1,b1 = f1.result()
            return np.concatenate([y0,y1]), max(b0,b1)
        modes = [('CPU (1 thread)', lambda sc: simulate(sc,'cpu'))]
        if ng >= 1: modes.append(('GPU x1', lambda sc: simulate(sc,'cuda:0')))
        if ng >= 2: modes.append(('GPU x2', dual))
        for n in sizes:
            sc = 1+.1*(2*qmc.LatinHypercube(2,seed=42).random(n)-1)
            ref, _ = simulate(sc,'cpu')
            cpu_median = None
            print(f'\nScenarios: {n:,}', flush=True)
            for name, fn in modes:
                fn(sc) # warm-up excluded from timing
                times, errs, bals = [], [], []
                for _ in range(repeats):
                    t0 = time.perf_counter()
                    out, bal = fn(sc) # blocking transfer to CPU includes GPU completion
                    times.append(time.perf_counter()-t0)
                    errs.append(float(np.max(np.abs(out-ref))))
                    bals.append(float(bal))
                if max(errs)>1e-9 or max(bals)>1e-9:
                    raise RuntimeError(f'Numerical verification failed: {name}')
                med = statistics.median(times)
                if cpu_median is None: cpu_median = med
                row = dict(scenarios=n, device=name, median_s=med, times_s=times,
                           speedup_vs_cpu=cpu_median/med, mean_yield_pct=float(out.mean()*100),
                           max_abs_yield_error_vs_cpu=max(errs), max_material_balance_error=max(bals))
                rows.append(row)
                print(f'{name:16s} {med:9.4f} s | speedup {cpu_median/med:7.3f}x | yield {out.mean()*100:.6f}% | error {max(errs):.2e}', flush=True)
    report = dict(timestamp_utc=datetime.now(timezone.utc).isoformat(), platform=platform.platform(),
                  torch=torch.__version__, cuda=torch.version.cuda, gpu_names=[torch.cuda.get_device_name(i) for i in range(ng)],
                  cpu_threads=1, repeats=repeats, seed=42, scenario_method='LHS', relative_variation=.1,
                  profile_K=PROFILE.tolist(), duration_min=100, step_min=DT, precision='float64',
                  timing='End-to-end integration, initialization and transfers; median after warm-up; two GPUs use disjoint subsets via two threads.', results=rows)
    path = Path(output); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(report,indent=2),encoding='utf-8')
    print(f'\nSaved: {path}', flush=True)
    return report

if __name__ == '__main__':
    report = run_benchmark()
