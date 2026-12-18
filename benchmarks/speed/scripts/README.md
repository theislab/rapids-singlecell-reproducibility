# Harmony, energy distance and Wilcoxon benchmarks

Scripts behind Supplementary Tables 2, 4 and 5 (rapids-singlecell 0.17.0). Each script runs two
warm-up runs and five timed runs in one process and prints every runtime and the median. Data
loading is not timed. Settings (data path, threads, GPUs, number of runs) are constants at the top
of each script.

| Benchmark | GPU (rapids-singlecell) | CPU baselines |
|---|---|---|
| Harmony, 213,082 cells | `harmony_250.py` | `harmonypy_250.py`, `harmony_r_250.R` |
| Harmony, 2,432,775 cells | `harmony_illumina.py` | `harmonypy_illumina.py`, `harmony_r_illumina.R` |
| Harmony, 11,441,407 cells | `harmony_cell_atlas.py` | `harmonypy_cell_atlas.py`, `harmony_r_cell_atlas.R` |
| Energy distance, PerturbAI atlas | `edist_gpu.py` | `edist_cpu.py` (pertpy) |
| Wilcoxon test, PerturbAI atlas | `wilcoxon_gpu.py` | `wilcoxon_cpu.py` (Scanpy with illico) |

## Data layout

The scripts read their inputs relative to `benchmarks/speed/` (the parent of this folder):

```
benchmarks/speed/
├── h5/harmony_250.h5ad          # 213,082 cells, obs["assay"], obsm["X_pca"]
└── zarr/
    ├── illumina_pca.zarr        # 2,432,775 cells, obs["donor_id"], obsm["X_pca"]
    ├── cell_atlas.zarr          # 11,441,407 cells, obs["donor_id"]
    ├── zarr_pca.npy             # PCs of cell_atlas.zarr
    ├── perturbai.zarr           # PerturbAI atlas, X and obs["target_gene"]
    ├── pca_perturbai.npy        # PCs of perturbai.zarr
    └── tahoe_merged.zarr        # Tahoe-100M, read by the 100M notebooks
```

`tahoe_merged.zarr` is built from the 14 public per-plate h5ad files of Tahoe-100M
(`plate1_filt_Vevo_Tahoe100M_WServicesFrom_ParseGigalab.h5ad` to `plate14_…`):

```sh
uv run python benchmarks/speed/scripts/tahoe_to_zarr.py <folder with the plate files>
```

The cells are concatenated on disk with `anndata.experimental.concat_on_disk`, and `obs` gains a
`plate` column. The Hugging Face release of Tahoe-100M is in Parquet; the Tahoe team's tutorial
covers its conversion to AnnData.

## Running

```sh
uv run python benchmarks/speed/scripts/harmony_illumina.py
Rscript --vanilla benchmarks/speed/scripts/harmony_r_illumina.R
```

The R scripts call Python to read the Zarr/HDF5 inputs; set `HARMONY_PYTHON` to an interpreter
with anndata, zarr and h5py if `python3` is not that environment. They need the R packages
`harmony` (2.0.5) and `RhpcBLASctl`.
