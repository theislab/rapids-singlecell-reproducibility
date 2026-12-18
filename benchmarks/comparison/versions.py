"""Which comparison scripts the installed rapids-singlecell can run."""

from __future__ import annotations

from importlib.metadata import PackageNotFoundError, packages_distributions, version

from packaging.version import Version

# Scripts that call rapids-singlecell functions newer than the oldest supported release,
# with the first release that has all of them. A script not listed runs on any version.
MINIMUM_RSC_VERSION: dict[str, str] = {
    "squidpy/spatial_neighbors.py": "0.18.0",  # gr.spatial_neighbors_from_builder, gr.neighbors
    "decoupler/activity_extra.py": "0.18.0",  # dcg.gsva, ora, viper, gsea, query_set
    "squidpy/nhood.py": "0.18.1",  # gr.nhood_enrichment, gr.interaction_matrix
    "squidpy/ripley.py": "0.18.1",  # gr.ripley
    "squidpy/sepal.py": "0.18.1",  # gr.sepal
    "scanpy_core/utilities.py": "0.19.0rc1",  # pp.normalize_shifted_clr
}


def installed_rsc_version() -> Version | None:
    """Version of the installed rapids-singlecell, whatever its CUDA-suffixed distribution name."""
    for distribution in packages_distributions().get("rapids_singlecell", []):
        try:
            return Version(version(distribution))
        except PackageNotFoundError:
            continue
    return None


def skip_reason(script: str, installed: Version | None) -> str | None:
    """Why `script` cannot run on `installed`, or None if it can."""
    minimum = MINIMUM_RSC_VERSION.get(script)
    if minimum is None or installed is None:
        # Without a known version, run it: a missing function then fails loudly instead of hiding.
        return None
    if installed < Version(minimum):
        return f"needs rapids-singlecell >= {minimum}, installed {installed}"
    return None
