from __future__ import annotations

import inspect

import numpy as np
import rapids_singlecell as rsc
import squidpy as sq

from benchmarks.comparison.arrays import capture
from benchmarks.comparison.report import write_report
from benchmarks.comparison.squidpy._shared import IMC_CLUSTER_KEY, load_imc

METHOD = "ripley"

adata = load_imc()
spatial = np.asarray(adata.obsm["spatial"], dtype=np.float64)
extent = np.ptp(spatial, axis=0)
# One explicit support for both implementations, so the comparison tests the statistic
# rather than each side's own default for the maximum distance.
MAX_DIST = float(0.25 * extent.max())
N_STEPS = 30
N_SIMULATIONS = 20


def seed_kwargs(function, seed):
    parameters = inspect.signature(function).parameters
    for name in ("rng", "seed"):
        if name in parameters:
            return {name: seed}
    return {}


def statistic(result, mode):
    """Observed statistic as a (clusters x bins) array, ordered identically on both sides."""
    frame = result[f"{mode}_stat"]
    value_column = "stats" if "stats" in frame.columns else frame.columns[-1]
    ordered = frame.sort_values([frame.columns[0], "bins"]) if "bins" in frame.columns else frame
    return ordered[value_column].to_numpy(dtype=float), np.asarray(result["bins"], dtype=float)


for mode in ("G", "L", "F"):
    common = {
        "cluster_key": IMC_CLUSTER_KEY,
        "mode": mode,
        "n_steps": N_STEPS,
        "max_dist": MAX_DIST,
        "n_simulations": N_SIMULATIONS,
        "copy": True,
    }
    reference = sq.gr.ripley(adata, **common, **seed_kwargs(sq.gr.ripley, 42))
    candidate = rsc.gr.ripley(adata, **common, **seed_kwargs(rsc.gr.ripley, 42))
    # The two implementations must return the same table layout, or ordering is not comparable.
    assert list(reference[f"{mode}_stat"].columns) == list(candidate[f"{mode}_stat"].columns), mode
    ref_stat, ref_bins = statistic(reference, mode)
    cand_stat, cand_bins = statistic(candidate, mode)
    capture(METHOD, f"{mode}.bins", reference=ref_bins, candidate=cand_bins)
    # G and L observed statistics are deterministic. F compares the data against random
    # reference points, which the two implementations draw differently, so it is evidence of
    # statistical agreement only. Simulations and p-values are never compared for the same reason.
    capture(METHOD, f"{mode}.statistic", reference=ref_stat, candidate=cand_stat)

write_report(
    method=METHOD,
    dataset="squidpy.datasets.imc",
    metrics=[],
    shape=adata.shape,
    reference_package="squidpy",
)
