"""Self-check for the logic that decides a verdict."""

from __future__ import annotations

import math

import numpy as np
import scipy.sparse as sp

from benchmarks.comparison.comparisons import (
    abs_allclose_excess,
    allclose_excess,
    graph_exact_agreement,
    graph_jaccard,
    pearson_correlation,
    relative_l2_max,
)
from benchmarks.comparison.evaluate import decide


def test_all_nan_candidate_does_not_correlate() -> None:
    """An absent measurement must not read as perfect agreement."""
    reference = np.arange(100.0)
    assert math.isnan(pearson_correlation(np.full(100, np.nan), reference))
    assert math.isnan(pearson_correlation(np.full(100, np.nan), np.full(100, np.nan)))
    assert not decide({"metric": "x", "observed": float("nan"), "comparison": ">=", "tolerance": 0.999})
    # A constant pair is still answerable: undefined correlation, but they do agree.
    assert pearson_correlation(np.ones(10), np.ones(10)) == 1.0
    assert pearson_correlation(np.zeros(10), np.ones(10)) == 0.0
    assert abs(pearson_correlation(reference, reference) - 1.0) < 1e-12


def test_strict_comparison_is_not_silently_relaxed() -> None:
    at_threshold = {"metric": "harmony", "observed": 0.95, "tolerance": 0.95}
    assert decide({**at_threshold, "comparison": ">="})
    assert not decide({**at_threshold, "comparison": ">"})
    assert decide({**at_threshold, "observed": 0.951, "comparison": ">"})


def test_abs_allclose_ignores_component_sign_but_not_real_error() -> None:
    """A principal component's sign is arbitrary; a difference in its magnitude is not."""
    reference = np.random.default_rng(0).normal(size=(200, 10))
    flipped = reference * np.where(np.arange(10) % 2 == 0, -1.0, 1.0)
    # The signed envelope reads a sign flip as total disagreement, which is why the gate on
    # PCA scores and loadings uses magnitudes.
    assert allclose_excess(flipped, reference) > 1.0
    assert abs_allclose_excess(flipped, reference) == 0.0
    perturbed = reference.copy()
    perturbed[0, 0] += 1.0
    assert abs_allclose_excess(perturbed, reference) > 1.0


def test_relative_l2_flags_a_scaled_component_and_a_degenerate_reference() -> None:
    reference = np.random.default_rng(1).normal(size=(200, 5))
    assert relative_l2_max(reference, reference) == 0.0
    scaled = reference.copy()
    scaled[:, 3] *= 1.5
    assert abs(relative_l2_max(scaled, reference) - 0.5) < 1e-9
    # A zero-norm reference component must not read as agreement: any difference against it
    # is infinitely relative, and returning 0 there would hide the whole component.
    degenerate = reference.copy()
    degenerate[:, 0] = 0.0
    assert math.isinf(relative_l2_max(reference, degenerate))
    assert relative_l2_max(degenerate, degenerate) == 0.0


def test_graph_exact_agreement_is_all_or_nothing_per_row() -> None:
    """`graph_jaccard` gives partial credit; this counts only rows that match completely."""
    dense = 1.0 - np.eye(4)
    same = sp.csr_matrix(dense)
    assert graph_exact_agreement(same, same) == 1.0
    changed = dense.copy()
    changed[0, 1] = 0.0
    differing = sp.csr_matrix(changed)
    assert graph_exact_agreement(same, differing) == 0.75
    assert graph_jaccard(same, differing) > graph_exact_agreement(same, differing)
    # Self-loops must not decide it: the two implementations disagree on storing the diagonal.
    with_diagonal = same.tolil()
    with_diagonal[0, 0] = 1.0
    assert graph_exact_agreement(with_diagonal.tocsr(), same) == 1.0


if __name__ == "__main__":
    for name, case in sorted(globals().items()):
        if name.startswith("test_"):
            case()
            print(f"ok {name}")


def test_scripts_needing_a_newer_rapids_singlecell_are_skipped() -> None:
    import ast
    from pathlib import Path

    from packaging.version import Version

    from benchmarks.comparison.versions import MINIMUM_RSC_VERSION, skip_reason

    # run_structured.py runs the suite on import, so read its SCRIPTS list from the source.
    runner = ast.parse((Path(__file__).parent / "run_structured.py").read_text())
    scripts = next(
        ast.literal_eval(node.value)
        for node in runner.body
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == "SCRIPTS" for t in node.targets)
    )
    assert set(MINIMUM_RSC_VERSION) <= set(scripts)
    assert skip_reason("squidpy/sepal.py", Version("0.17.0")) == "needs rapids-singlecell >= 0.18.1, installed 0.17.0"
    assert skip_reason("squidpy/sepal.py", Version("0.18.1")) is None
    # A release candidate of the minimum release is new enough.
    assert skip_reason("scanpy_core/utilities.py", Version("0.19.0rc1")) is None
    assert skip_reason("scanpy_core/utilities.py", Version("0.18.1")) is not None
    # Unlisted scripts run on any version, and an unknown version never skips.
    assert skip_reason("scanpy_core/harmony.py", Version("0.1.0")) is None
    assert skip_reason("squidpy/sepal.py", None) is None
