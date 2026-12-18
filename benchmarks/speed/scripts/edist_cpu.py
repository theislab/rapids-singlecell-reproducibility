"""Run with: python edist_cpu.py. Edit the settings below as needed."""

from __future__ import annotations

from importlib.metadata import version
from pathlib import Path
from statistics import median
from time import perf_counter

import anndata as ad
import numba
import numpy as np
import pandas as pd
import pertpy as pt
import zarr
from threadpoolctl import threadpool_limits

DATA_PATH = Path(__file__).resolve().parents[1] / "zarr" / "perturbai.zarr"
PCA_PATH = DATA_PATH.parent / "pca_perturbai.npy"
GROUPBY = "target_gene"
CONTROL = "Non_target"
N_THREADS = 64  # 32 physical cores, 64 hardware threads.
WARMUPS = 2
REPEATS = 5

# Pertpy's non-bootstrap energy-distance kernels use Numba's thread count.
numba.set_num_threads(N_THREADS)
threadpool_limits(limits=N_THREADS)

# Load the same labels and saved PCs as edist_gpu.py, without expression data.
group = zarr.open_group(DATA_PATH, mode="r")
obs = pd.DataFrame(
    {GROUPBY: ad.io.read_elem(group["obs"][GROUPBY])},
    index=ad.io.read_elem(group["obs"][group["obs"].attrs["_index"]]),
)
adata = ad.AnnData(obs=obs, obsm={"X_pca": np.load(PCA_PATH)})
distance = pt.tl.Distance(metric="edistance", obsm_key="X_pca")
n_groups = obs[GROUPBY].nunique()

print(f"pertpy {version('pertpy')}: {pt.__file__}")
print(f"CPU threads: {N_THREADS}")
print(f"Input: {adata.obsm['X_pca'].shape}, dtype={adata.obsm['X_pca'].dtype}")
print(f"Energy distance: groupby={GROUPBY!r}, control={CONTROL!r}, groups={n_groups}")

# Time the full public call and output; loading and thread setup are excluded.
times = []
for run in range(WARMUPS + REPEATS):
    start = perf_counter()
    result = distance.onesided_distances(
        adata, groupby=GROUPBY, selected_group=CONTROL, show_progressbar=False
    )
    elapsed = perf_counter() - start
    assert len(result) == n_groups and np.isfinite(result.to_numpy()).all()
    del result
    if run < WARMUPS:
        print(f"Warmup {run + 1}/{WARMUPS}: {elapsed:.3f} s", flush=True)
    else:
        times.append(elapsed)
        print(f"Run {len(times)}/{REPEATS}: {elapsed:.3f} s", flush=True)
print(f"Median: {median(times):.3f} s; range: {min(times):.3f}–{max(times):.3f} s")
