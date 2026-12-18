# rapids_singlecell-reproducibility

This repository contains all scripts to reproduce the associated publication.

## Use cases

- [`benchmarks/speed/notebooks`](benchmarks/speed/notebooks) contains the matching CPU and GPU
  benchmark notebooks for 1 million (`1M_bench_*`), 11.4 million (`10M_bench_*`) and 100 million
  cells (`100M_bench_*`), as run with rapids-singlecell 0.17.0. The notebooks are committed
  without outputs: they were developed before the 0.17.0 release, and the runs in the
  supplementary tables were made with them afterwards on 0.17.0.
- [`benchmarks/speed/scripts`](benchmarks/speed/scripts) contains the Harmony, energy distance
  and Wilcoxon benchmark scripts behind Supplementary Tables 2 and 6, and
  [`tahoe_to_zarr.py`](benchmarks/speed/scripts/tahoe_to_zarr.py), which merges the public
  per-plate h5ad files of Tahoe-100M into the chunked Zarr store that the Dask-based 100 million
  cell workflow ([`100M_bench_gpu.ipynb`](benchmarks/speed/notebooks/100M_bench_gpu.ipynb)) reads.
- [`benchmarks/speed/supplementary_tables.xlsx`](benchmarks/speed/supplementary_tables.xlsx)
  contains Supplementary Tables 1 to 3, 5 and 6 and the runtime of every individual run. To read
  them on GitHub, see [`TABLES.md`](benchmarks/speed/TABLES.md) or the CSVs in
  [`benchmarks/speed/tables`](benchmarks/speed/tables); regenerate both with
  `uv run benchmarks/speed/export_tables.py`. Supplementary Table 4 (agreement between
  rapids-singlecell and its CPU references) summarizes
  [`COMPARISON_RESULTS.md`](COMPARISON_RESULTS.md).
- [`benchmarks/speed/environment`](benchmarks/speed/environment) lists the installed packages of
  the 0.17.0 benchmark environments (x86_64 and aarch64, CUDA 12 and 13).
- [`benchmarks/speed/runtime_plots.ipynb`](benchmarks/speed/runtime_plots.ipynb) draws the runtime
  and speedup figures in [`benchmarks/speed/figs`](benchmarks/speed/figs) from the per-run timings in
  [`benchmarks/speed/data`](benchmarks/speed/data) (`S1.csv`: 1 million cells, `S2.csv`: Harmony,
  `S3a.csv`/`S3b.csv`: 11.4 million and 100 million cells), the same runs as in the supplementary tables.

## Environment

`pyproject.toml` and `uv.lock` pin the environment the benchmarks use (rapids-singlecell 0.17.0,
CUDA 13, Python 3.13) and the CPU reference packages. `uv sync` installs
it, including this repository in editable mode.

## CPU/GPU equivalence

[`benchmarks/comparison`](benchmarks/comparison) runs scanpy, squidpy, decoupler or pertpy on the
CPU and rapids-singlecell on the GPU on the same input (`scanpy_core/`, `scanpy_extended/`,
`squidpy/`, `decoupler/`, `pertpy/`, `biological_pipeline/`). Each script stores both outputs as
Zarr; [`evaluate.py`](benchmarks/comparison/evaluate.py) then computes the comparison metrics and
scores them against [`criteria.py`](benchmarks/comparison/criteria.py), the one place thresholds
are written.

```bash
uv run benchmarks/comparison/run_structured.py                               # everything
uv run benchmarks/comparison/run_structured.py scanpy_core/preprocessing.py  # a subset
EQUIVALENCE_OUT=<run> uv run benchmarks/comparison/evaluate.py             # re-score a run, no GPU
```

Scripts that need a newer rapids-singlecell than the installed one are skipped, not failed: the
minimum version of each is listed in `benchmarks/comparison/versions.py`, and the report names the
skipped scripts and why. With the pinned 0.17.0, `spatial_neighbors`, `nhood`, `ripley`, `sepal`,
`scanpy_core/utilities` and `decoupler/activity_extra` are skipped.

Everything a run writes goes to `out/`, or to `$EQUIVALENCE_OUT`. The same suite ships as a container, which needs only an
NVIDIA driver on the host:

```bash
docker build -t rsc-equivalence .
docker run --rm --gpus all -v "$PWD/out:/out" rsc-equivalence
```

### Results

[`COMPARISON_RESULTS.md`](COMPARISON_RESULTS.md) is the generated report of the last full run: hardware, package
versions, every criterion with its observed value, and every measurement recorded without a
verdict. It is the only committed output. To update it after a full run:

```bash
cp out/report/summary.md COMPARISON_RESULTS.md
```

### Criteria

- Preprocessing, HVG selection, PCA and ligrec means use `numpy.allclose` with `atol` raised to float32
  resolution; the value at numpy's default `atol` is reported alongside, without a verdict. Other
  outputs are gated on correlation or agreement.
- UMAP is held to the CPU's own seed-to-seed variation.
- Harmony compares `harmony2` with harmonypy 2, both with `max_iter_harmony=20`.

### Coverage added after the first run, and known gaps

- `spatial_neighbors`, `nhood`, `ripley`, `sepal`, `aggregate`, `scanpy_core_utilities` and
  `decoupler_methods_extra` were added after the run that produced `COMPARISON_RESULTS.md`. They have
  not been measured on a GPU yet, and their gating thresholds mirror the nearest existing group and
  have not been reviewed. Ripley `F`, the neighbourhood-enrichment z-score and the GSEA adjusted
  p-values depend on random draws that differ between implementations, so they are recorded
  without a verdict.
- Not compared: `pp.dsb` and `pp.wnn` (their references are R packages), `normalize_shifted_clr`
  with `alpha=None`, `calculate_niche`, `Distance.bootstrap`, and multi-GPU execution.
  `gr.neighbors` is a module of graph-builder classes, exercised only through
  `spatial_neighbors_from_builder`, and `ptg.MeanVar` is the result type of `Distance.bootstrap`.
