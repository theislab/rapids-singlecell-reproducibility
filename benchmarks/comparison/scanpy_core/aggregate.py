from __future__ import annotations

import numpy as np
import rapids_singlecell as rsc
import scanpy as sc

from benchmarks.comparison.arrays import capture
from benchmarks.comparison.report import write_report

METHOD = "aggregate"
FUNCS = ["sum", "mean", "var", "count_nonzero"]


def host(matrix):
    matrix = rsc.get.X_to_CPU(matrix)
    return matrix.toarray() if hasattr(matrix, "toarray") else np.asarray(matrix)


def compare(case, adata, by):
    reference = sc.get.aggregate(adata, by=by, func=FUNCS)
    gpu = adata.copy()
    rsc.get.anndata_to_GPU(gpu)
    candidate = rsc.get.aggregate(gpu, by=by, func=FUNCS)
    np.testing.assert_array_equal(reference.obs_names, candidate.obs_names)
    np.testing.assert_array_equal(reference.var_names, candidate.var_names)
    for func in FUNCS:
        capture(
            METHOD,
            f"{case}.{func}",
            reference=host(reference.layers[func]),
            candidate=host(candidate.layers[func]),
        )


# Dense input with published group labels.
labelled = sc.datasets.pbmc68k_reduced()
compare("dense", labelled, "bulk_labels")

# Sparse count input, grouped by seeded arbitrary labels (pbmc3k has no annotation).
counts = sc.datasets.pbmc3k()
counts.obs["group"] = np.random.default_rng(0).choice([f"g{i}" for i in range(5)], counts.n_obs)
counts.obs["group"] = counts.obs["group"].astype("category")
compare("sparse", counts, "group")

write_report(METHOD, "scanpy.datasets.pbmc68k_reduced + pbmc3k", [], shape=labelled.shape)
