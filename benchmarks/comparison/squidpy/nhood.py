from __future__ import annotations

import inspect

import numpy as np
import rapids_singlecell as rsc
import squidpy as sq

from benchmarks.comparison.arrays import capture
from benchmarks.comparison.report import write_report
from benchmarks.comparison.squidpy._shared import IMC_CLUSTER_KEY, load_imc

METHOD = "nhood"

adata = load_imc()
SEED = 42


def seed_kwargs(function, seed):
    """Squidpy renamed `seed` to `rng` between releases; pass whichever this build accepts."""
    parameters = inspect.signature(function).parameters
    for name in ("rng", "seed"):
        if name in parameters:
            return {name: seed}
    return {}


# Interaction matrix: deterministic counts, in each of the supported normalizations.
for case, kwargs in {
    "counts": {},
    "normalized": {"normalized": True},
    "weighted": {"weights": True},
}.items():
    reference = sq.gr.interaction_matrix(adata, cluster_key=IMC_CLUSTER_KEY, copy=True, **kwargs)
    candidate = rsc.gr.interaction_matrix(adata, cluster_key=IMC_CLUSTER_KEY, copy=True, **kwargs)
    np.testing.assert_array_equal(np.shape(reference), np.shape(candidate))
    capture(METHOD, f"interaction_matrix.{case}", reference=np.asarray(reference), candidate=np.asarray(candidate))

# Neighbourhood enrichment. The observed counts are deterministic. The z-score is estimated
# from permutations and the two implementations draw different permutations, so it is
# recorded as evidence and agrees only statistically.
reference = sq.gr.nhood_enrichment(
    adata,
    cluster_key=IMC_CLUSTER_KEY,
    n_perms=1000,
    copy=True,
    show_progress_bar=False,
    **seed_kwargs(sq.gr.nhood_enrichment, SEED),
)
candidate = rsc.gr.nhood_enrichment(
    adata, cluster_key=IMC_CLUSTER_KEY, n_perms=1000, copy=True, **seed_kwargs(rsc.gr.nhood_enrichment, SEED)
)


def field(result, *names):
    """Named field of an enrichment result; the count field is `counts` in squidpy 1.8 and
    `count` in the rapids-singlecell docstring, so accept either."""
    for name in names:
        if hasattr(result, name):
            return getattr(result, name)
    raise AttributeError(f"none of {names} on {type(result).__name__}")


ref_zscore, ref_count = field(reference, "zscore"), field(reference, "counts", "count")
cand_zscore, cand_count = field(candidate, "zscore"), field(candidate, "counts", "count")
capture(METHOD, "nhood_enrichment.count", reference=np.asarray(ref_count), candidate=np.asarray(cand_count))
capture(METHOD, "nhood_enrichment.zscore", reference=np.asarray(ref_zscore), candidate=np.asarray(cand_zscore))

write_report(
    method=METHOD,
    dataset="squidpy.datasets.imc",
    metrics=[],
    shape=adata.shape,
    reference_package="squidpy",
)
