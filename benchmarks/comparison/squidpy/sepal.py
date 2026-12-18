from __future__ import annotations

import numpy as np
import rapids_singlecell as rsc
import squidpy as sq

from benchmarks.comparison.arrays import capture
from benchmarks.comparison.report import write_report
from benchmarks.comparison.squidpy._shared import load_imc

METHOD = "sepal"

adata = load_imc()
# Sepal is defined on a regular lattice. Build one hexagonal-grid graph with squidpy and give
# both implementations that same graph, so only the diffusion solver is being compared.
sq.gr.spatial_neighbors(adata, coord_type="grid", n_neighs=6, key_added="grid")
adata.X = adata.X.astype(np.float64)

common = {"max_neighs": 6, "connectivity_key": "grid_connectivities", "n_iter": 30000, "copy": True}
reference = sq.gr.sepal(adata, n_jobs=1, show_progress_bar=False, **common)
candidate = rsc.gr.sepal(adata, dtype=np.float64, **common)

np.testing.assert_array_equal(reference.index, candidate.index)
capture(
    METHOD,
    "sepal_score",
    reference=reference.iloc[:, 0].to_numpy(dtype=float),
    candidate=candidate.iloc[:, 0].to_numpy(dtype=float),
)
# Genes that did not converge are NaN on either side; whether both sides agree on which
# ones is part of the comparison (`nan_mask_agreement`).

write_report(
    method=METHOD,
    dataset="squidpy.datasets.imc",
    metrics=[],
    shape=adata.shape,
    reference_package="squidpy",
)
