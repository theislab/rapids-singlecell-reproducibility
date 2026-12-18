"""Run with: python harmony_cell_atlas.py. Edit the settings below as needed."""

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

DATA_DIR = Path(__file__).resolve().parents[1] / "zarr"
KEY = "donor_id"  # Also try "author_experimental_id".
N_PCS = 50
WARMUPS = 2
REPEATS = 5
HARMONY = {
    "flavor": "harmony2",
    "dtype": "float32",
    "random_state": 0,  # Matches the notebooks' default seed; resets on every call.
    "n_clusters": 100,
    "max_iter_harmony": 10,
    "max_iter_clustering": 4,
    "tol_harmony": -float("inf"),  # Disable early stopping in both loops.
    "tol_clustering": -float("inf"),
    "block_proportion": 0.05,
    "correction_method": None,  # Automatic; also accepts "fast" or "batched".
    "colsum_algo": None,  # Automatic deterministic selection.
    "verbose": True,
}

rmm.reinitialize(managed_memory=False, pool_allocator=True)
cp.cuda.set_allocator(rmm_cupy_allocator)

# Load only the batch labels, cell IDs, and saved PCs, without expression data.
group = zarr.open_group(DATA_DIR / "cell_atlas.zarr", mode="r")
obs = pd.DataFrame(
    {KEY: ad.io.read_elem(group["obs"][KEY])},
    index=ad.io.read_elem(group["obs"][group["obs"].attrs["_index"]]),
)
pca = np.load(DATA_DIR / "zarr_pca.npy", mmap_mode="r")[:, :N_PCS]
adata = ad.AnnData(obs=obs, obsm={"X_pca": cp.asarray(pca, dtype="float32", order="C")})
del pca

print(f"rapids-singlecell {rsc.__version__}: {rsc.__file__}")
print(f"GPU: {cp.cuda.runtime.getDeviceProperties(0)['name'].decode()}")
print(f"RMM: {type(rmm.mr.get_current_device_resource()).__name__}")
print(f"Input: {adata.obsm['X_pca'].shape}, key={KEY!r}, batches={obs[KEY].nunique()}")
print(f"Harmony settings: {HARMONY}")
print("Early stopping disabled: the non-convergence warning is expected.")

# Time the full API call, including CPU output; loading and GPU input transfer are excluded.
times = []
for run in range(WARMUPS + REPEATS):
    cp.cuda.runtime.deviceSynchronize()
    start = perf_counter()
    rsc.pp.harmony_integrate(adata, key=KEY, **HARMONY)
    cp.cuda.runtime.deviceSynchronize()
    elapsed = perf_counter() - start
    if run < WARMUPS:
        print(f"Warmup {run + 1}/{WARMUPS}: {elapsed:.3f} s", flush=True)
    else:
        times.append(elapsed)
        print(f"Run {len(times)}/{REPEATS}: {elapsed:.3f} s", flush=True)
print(f"Median: {median(times):.3f} s; range: {min(times):.3f}–{max(times):.3f} s")
