"""Run with: python harmonypy_cell_atlas.py. Edit the settings below as needed."""

from __future__ import annotations

from pathlib import Path
from statistics import median
from time import perf_counter

import anndata as ad
import harmonypy as hm
import numpy as np
import pandas as pd
import zarr
from threadpoolctl import threadpool_limits

DATA_DIR = Path(__file__).resolve().parents[1] / "zarr"
KEY = "donor_id"  # Also try "author_experimental_id".
N_PCS = 50
N_CORES = 8
WARMUPS = 2
REPEATS = 5
HARMONY = {
    "random_state": 0,
    "nclust": 100,
    "max_iter_harmony": 10,
    "max_iter_kmeans": 4,
    "epsilon_harmony": -float("inf"),
    "epsilon_cluster": -float("inf"),
    "block_size": 0.05,
    "theta": 2.0,
    "sigma": 0.1,
    "lamb": None,  # Dynamic lambda, matching Harmony2.
    "alpha": 0.2,
    "tau": 0,
    "batch_prop_cutoff": 1e-5,
    "ncores": N_CORES,
    "verbose": True,
}
threadpool_limits(limits=N_CORES)

# Read labels, cell IDs, and PCs only; the public API uses float64 arrays.
group = zarr.open_group(DATA_DIR / "cell_atlas.zarr", mode="r")
obs = pd.DataFrame(
    {KEY: ad.io.read_elem(group["obs"][KEY])},
    index=ad.io.read_elem(group["obs"][group["obs"].attrs["_index"]]),
)
pca = np.ascontiguousarray(
    np.load(DATA_DIR / "zarr_pca.npy", mmap_mode="r")[:, :N_PCS], dtype=np.float64
)

print(f"harmonypy {hm.__version__}: {hm.__file__}")
print("Precision: float64 input/output; float32 native computation.")
print(
    f"Input: {pca.shape}, dtype={pca.dtype}, key={KEY!r}, batches={obs[KEY].nunique()}"
)
print(f"CPU threads: {N_CORES}; Harmony settings: {HARMONY}")
print("Fixed Harmony rounds; initialization keeps its backend stopping rules.")

# Time the public call and corrected output; loading and dtype conversion are excluded.
times = []
for run in range(WARMUPS + REPEATS):
    start = perf_counter()
    result = hm.run_harmony(pca, obs, KEY, **HARMONY)
    corrected = result.Z_corr
    elapsed = perf_counter() - start
    assert len(result.objective_harmony) == HARMONY["max_iter_harmony"] + 1
    assert (
        result.kmeans_rounds
        == [HARMONY["max_iter_kmeans"]] * HARMONY["max_iter_harmony"]
    )
    assert corrected.shape == pca.shape and corrected.dtype == np.float64
    del corrected, result
    if run < WARMUPS:
        print(f"Warmup {run + 1}/{WARMUPS}: {elapsed:.3f} s", flush=True)
    else:
        times.append(elapsed)
        print(f"Run {len(times)}/{REPEATS}: {elapsed:.3f} s", flush=True)
print(f"Median: {median(times):.3f} s; range: {min(times):.3f}–{max(times):.3f} s")
