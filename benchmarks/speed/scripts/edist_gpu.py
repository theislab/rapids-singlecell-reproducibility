"""Run with: python edist_gpu.py. Edit the settings below as needed."""

from __future__ import annotations

from pathlib import Path
from statistics import median
from time import perf_counter

import anndata as ad
import cupy as cp
import numpy as np
import pandas as pd
import rmm
import zarr
from rmm.allocators.cupy import rmm_cupy_allocator

import rapids_singlecell as rsc

DATA_PATH = Path(__file__).resolve().parents[1] / "zarr" / "perturbai.zarr"
PCA_PATH = DATA_PATH.parent / "pca_perturbai.npy"
GROUPBY = "target_gene"
CONTROL = "Non_target"
GPU_IDS = [0, 1]
WARMUPS = 2
REPEATS = 5

rmm.reinitialize(managed_memory=False, pool_allocator=True, devices=GPU_IDS)
cp.cuda.set_allocator(rmm_cupy_allocator)

# Load only labels, cell IDs, and the saved PCs, preserving their dtype and order.
group = zarr.open_group(DATA_PATH, mode="r")
obs = pd.DataFrame(
    {GROUPBY: ad.io.read_elem(group["obs"][GROUPBY])},
    index=ad.io.read_elem(group["obs"][group["obs"].attrs["_index"]]),
)
adata = ad.AnnData(obs=obs, obsm={"X_pca": np.load(PCA_PATH)})
distance = rsc.ptg.Distance(metric="edistance", obsm_key="X_pca")
n_groups = obs[GROUPBY].nunique()

print(f"rapids-singlecell {rsc.__version__}: {rsc.__file__}")
for device_id in GPU_IDS:
    print(
        f"GPU {device_id}: {cp.cuda.runtime.getDeviceProperties(device_id)['name'].decode()}"
    )
print(f"RMM: {type(rmm.mr.get_current_device_resource()).__name__}")
print(f"Input: {adata.obsm['X_pca'].shape}, dtype={adata.obsm['X_pca'].dtype}")
print(f"Energy distance: groupby={GROUPBY!r}, control={CONTROL!r}, groups={n_groups}")

# Time the full public call, including GPU transfers and CPU output; exclude loading.
times = []
for run in range(WARMUPS + REPEATS):
    for device_id in GPU_IDS:
        with cp.cuda.Device(device_id):
            cp.cuda.runtime.deviceSynchronize()
    start = perf_counter()
    result = distance.onesided_distances(
        adata, groupby=GROUPBY, selected_group=CONTROL, multi_gpu=GPU_IDS
    )
    for device_id in GPU_IDS:
        with cp.cuda.Device(device_id):
            cp.cuda.runtime.deviceSynchronize()
    elapsed = perf_counter() - start
    assert len(result) == n_groups and np.isfinite(result.to_numpy()).all()
    del result
    if run < WARMUPS:
        print(f"Warmup {run + 1}/{WARMUPS}: {elapsed:.3f} s", flush=True)
    else:
        times.append(elapsed)
        print(f"Run {len(times)}/{REPEATS}: {elapsed:.3f} s", flush=True)
print(f"Median: {median(times):.3f} s; range: {min(times):.3f}–{max(times):.3f} s")
