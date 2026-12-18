"""Run with: python wilcoxon_gpu.py. Edit the settings below as needed."""

from __future__ import annotations

from pathlib import Path
from statistics import median
from time import perf_counter

import anndata as ad
import cupy as cp
import pandas as pd
import rmm
import zarr
from rmm.allocators.cupy import rmm_cupy_allocator

import rapids_singlecell as rsc

DATA_PATH = Path(__file__).resolve().parents[1] / "zarr" / "perturbai.zarr"
GROUPBY = "target_gene"
CONTROL = "Non_target"
REFERENCES = (CONTROL, "rest")
GPU_IDS = [0, 1]
WARMUPS = 2
REPEATS = 5

rmm.reinitialize(managed_memory=False, pool_allocator=True, devices=GPU_IDS)
cp.cuda.set_allocator(rmm_cupy_allocator)

# Keep the notebook's host CSR input; load only expression, labels, and IDs.
group = zarr.open(DATA_PATH, mode="r")
obs = pd.DataFrame(
    {GROUPBY: ad.io.read_elem(group["obs"][GROUPBY])},
    index=ad.io.read_elem(group["obs"][group["obs"].attrs["_index"]]),
)
obs[GROUPBY] = obs[GROUPBY].astype("category").cat.remove_unused_categories()
var = pd.DataFrame(index=ad.io.read_elem(group["var"][group["var"].attrs["_index"]]))
adata = ad.AnnData(X=ad.io.read_elem(group["X"]).tocsr(), obs=obs, var=var)

print(f"rapids-singlecell {rsc.__version__}: {rsc.__file__}")
for gpu in GPU_IDS:
    name = cp.cuda.runtime.getDeviceProperties(gpu)["name"].decode()
    print(
        f"GPU {gpu}: {name}; RMM: {type(rmm.mr.get_per_device_resource(gpu)).__name__}"
    )
print(f"Input: {adata.shape}, key={GROUPBY!r}, groups={obs[GROUPBY].nunique()}")
print(f"References: {REFERENCES}; all genes, tie_correct=True, use_raw=False")
print(
    "Input is used as stored, without normalization/log1p; this is a speed benchmark."
)

# Time the complete API call, including GPU transfers and host results; loading is excluded.
for reference in REFERENCES:
    print(f"\nReference: {reference}", flush=True)
    times = []
    for run in range(WARMUPS + REPEATS):
        for gpu in GPU_IDS:
            with cp.cuda.Device(gpu):
                cp.cuda.runtime.deviceSynchronize()
        start = perf_counter()
        rsc.tl.rank_genes_groups(
            adata,
            groupby=GROUPBY,
            reference=reference,
            method="wilcoxon",
            tie_correct=True,
            use_raw=False,
            n_genes=adata.n_vars,
            multi_gpu=GPU_IDS,
        )
        for gpu in GPU_IDS:
            with cp.cuda.Device(gpu):
                cp.cuda.runtime.deviceSynchronize()
        elapsed = perf_counter() - start
        del adata.uns["rank_genes_groups"]
        if run < WARMUPS:
            print(f"Warmup {run + 1}/{WARMUPS}: {elapsed:.3f} s", flush=True)
        else:
            times.append(elapsed)
            print(f"Run {len(times)}/{REPEATS}: {elapsed:.3f} s", flush=True)
    print(f"Median: {median(times):.3f} s; range: {min(times):.3f}–{max(times):.3f} s")
