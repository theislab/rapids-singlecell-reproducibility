from __future__ import annotations

import numpy as np
import rapids_singlecell as rsc
import squidpy as sq
from scipy.spatial import cKDTree

from benchmarks.comparison.arrays import capture
from benchmarks.comparison.report import write_report
from benchmarks.comparison.squidpy._shared import load_imc

METHOD = "spatial_neighbors"

adata = load_imc()
coords = np.asarray(adata.obsm["spatial"], dtype=np.float64)

# A radius derived from the data, so the same value is used by both implementations and the
# comparison does not depend on either side's own distance heuristic.
kth = cKDTree(coords).query(coords, k=7)[0][:, -1]
RADIUS = float(1.5 * np.median(kth))


def graphs(result):
    """Connectivities and distances, in the order both libraries return them."""
    connectivities, distances = result
    return connectivities, distances


def compare(case, reference, candidate):
    ref_conn, ref_dist = graphs(reference)
    cand_conn, cand_dist = graphs(candidate)
    np.testing.assert_array_equal(ref_conn.shape, cand_conn.shape)
    capture(METHOD, f"{case}.connectivities", reference=ref_conn, candidate=cand_conn)
    capture(METHOD, f"{case}.distances", reference=ref_dist, candidate=cand_dist)


# Each rsc function has a same-named squidpy function with the same arguments.
CASES = {
    "knn": ("spatial_neighbors_knn", {"n_neighs": 6}),
    "radius": ("spatial_neighbors_radius", {"radius": RADIUS}),
    "delaunay": ("spatial_neighbors_delaunay", {}),
    "grid": ("spatial_neighbors_grid", {"n_neighs": 6, "n_rings": 2}),
    "knn_set_diag_spectral": ("spatial_neighbors_knn", {"n_neighs": 6, "set_diag": True, "transform": "spectral"}),
}
for case, (name, kwargs) in CASES.items():
    reference = getattr(sq.gr, name)(adata, copy=True, **kwargs)
    candidate = getattr(rsc.gr, name)(adata, copy=True, **kwargs)
    compare(case, reference, candidate)

# The builder entry point, with a builder constructed from each library's own namespace.
for case, builder, kwargs in (
    ("builder_knn", "KNNBuilder", {"n_neighs": 6}),
    ("builder_radius", "RadiusBuilder", {"radius": RADIUS}),
):
    reference = sq.gr.spatial_neighbors_from_builder(
        adata, builder=getattr(sq.gr.neighbors, builder)(**kwargs), copy=True
    )
    candidate = rsc.gr.spatial_neighbors_from_builder(
        adata, builder=getattr(rsc.gr.neighbors, builder)(**kwargs), copy=True
    )
    compare(case, reference, candidate)

write_report(
    method=METHOD,
    dataset="squidpy.datasets.imc",
    metrics=[],
    shape=adata.shape,
    reference_package="squidpy",
)
