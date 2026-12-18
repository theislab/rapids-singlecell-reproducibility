"""Run with: python wilcoxon_cpu.py. Edit the settings below as needed."""

from __future__ import annotations

from importlib.metadata import version
from pathlib import Path
from statistics import median
from time import perf_counter

import anndata as ad
import numba
import pandas as pd
import scanpy as sc
import zarr
from threadpoolctl import threadpool_limits

DATA_PATH = Path(__file__).resolve().parents[1] / "zarr" / "perturbai.zarr"
GROUPBY = "target_gene"
CONTROL = "Non_target"
REFERENCES = (CONTROL, "rest")
N_THREADS = 64  # 32 physical cores, 64 hardware threads.
WARMUPS = 2
REPEATS = 5

sc.settings.n_jobs = N_THREADS  # Scanpy passes this to Illico's worker pool.
numba.set_num_threads(N_THREADS)
threadpool_limits(limits=N_THREADS)

# Keep the notebook's host CSR input; load only expression, labels, and IDs.
group = zarr.open(DATA_PATH, mode="r")
obs = pd.DataFrame(
    {GROUPBY: ad.io.read_elem(group["obs"][GROUPBY])},
    index=ad.io.read_elem(group["obs"][group["obs"].attrs["_index"]]),
)
obs[GROUPBY] = obs[GROUPBY].astype("category").cat.remove_unused_categories()
var = pd.DataFrame(index=ad.io.read_elem(group["var"][group["var"].attrs["_index"]]))
adata = ad.AnnData(X=ad.io.read_elem(group["X"]).tocsr(), obs=obs, var=var)

print(f"Scanpy {sc.__version__}: {sc.__file__}; Illico {version('illico')}")
print(f"CPU threads: {N_THREADS}; method=wilcoxon_illico")
print(f"Input: {adata.shape}, key={GROUPBY!r}, groups={obs[GROUPBY].nunique()}")
print(f"References: {REFERENCES}; all genes, tie_correct=True, use_raw=False")
print(
    "Input is used as stored, without normalization/log1p; this is a speed benchmark."
)

# Time the complete API call, excluding loading and deleting the previous result.
for reference in REFERENCES:
    print(f"\nReference: {reference}", flush=True)
    times = []
    for run in range(WARMUPS + REPEATS):
        start = perf_counter()
        sc.tl.rank_genes_groups(
            adata,
            groupby=GROUPBY,
            reference=reference,
            method="wilcoxon_illico",
            tie_correct=True,
            use_raw=False,
            n_genes=adata.n_vars,
        )
        elapsed = perf_counter() - start
        del adata.uns["rank_genes_groups"]
        if run < WARMUPS:
            print(f"Warmup {run + 1}/{WARMUPS}: {elapsed:.3f} s", flush=True)
        else:
            times.append(elapsed)
            print(f"Run {len(times)}/{REPEATS}: {elapsed:.3f} s", flush=True)
    print(f"Median: {median(times):.3f} s; range: {min(times):.3f}–{max(times):.3f} s")
