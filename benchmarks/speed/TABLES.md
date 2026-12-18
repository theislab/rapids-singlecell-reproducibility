# Supplementary tables

Generated from `supplementary_tables.xlsx` by `export_tables.py`; do not edit by hand.
The workbook is the source: every number in Tables 1 to 3, 5 and 6 is a formula over the run tabs.
The run tabs are only in `tables/`, as CSV.

## Overview

**rapids-singlecell supplementary tables**

| Tab | Content |
|---|---|
| Table 1 | Runtime per step of the standard workflow on 1 million cells |
| Table 2 | Runtime of Harmony batch correction |
| Table 3 | Runtime per step of the out-of-core workflows on 11.4 million and 100 million cells |
| Table 5 | Energy and peak memory per benchmark |
| Table 6 | Runtime of the energy distance and of Wilcoxon rank-sum tests |
| Run totals | Per-run sums of the step runtimes that feed the total rows of Tables 1 and 3 |
| Workflow runs | Every run of the notebook benchmarks on 1 million, 11.4 million and 100 million cells |
| Script runs | Every run of the Harmony, energy distance and Wilcoxon benchmarks, the workstation Harmony baselines, and energy and memory |

_Every number in Tables 1 to 3, 5 and 6 is a formula over the two run tabs._

_Source of the run tabs: benchmark runs of rapids-singlecell v0.17.0 on dedicated benchmarking hardware; the workstation Harmony baselines were run by the authors. The columns 'Mean of timed runs' to 'Median of timed runs' are computed in this workbook._

_Supplementary Table 4 (agreement between rapids-singlecell and its CPU reference implementations) is not part of this workbook. Its values come from the CPU/GPU equivalence report, benchmarks/comparison/COMPARISON_RESULTS.md in the reproducibility repository._

## Table 1

**Supplementary Table 1. Runtime per step of the standard workflow on 1 million cells**

Runtimes in seconds, mean ± SD of five timed runs after one warm-up run. CPU: Scanpy on an AMD EPYC 9654 (32 cores, 64 threads). GPU: rapids-singlecell on a single GPU; the RTX 5090 ran with managed memory. The total is the sum of all analysis steps and excludes data loading.

| Step | CPU | B200 | H200 | RTX PRO 6000 BSE | RTX 5090 | Speedup, B200 over CPU |
|---|---|---|---|---|---|---|
| Flag mitochondrial genes | 0.00105 ± 0.00014 | 0.00197 ± 0.00148 | 0.00117 ± 0.00002 | 0.00107 ± 0.00027 | 0.00079 ± 0.00024 | 0.54× |
| Quality-control metrics | 28.0 ± 1.0 | 0.0808 ± 0.0072 | 0.115 ± 0.005 | 0.128 ± 0.001 | 0.141 ± 0.021 | 346× |
| Filter cells | 5.20 ± 0.49 | 0.252 ± 0.013 | 0.345 ± 0.041 | 0.280 ± 0.003 | 4.35 ± 0.01 | 20.6× |
| Garbage collection | 0.268 ± 0.031 | not timed | not timed | not timed | not timed |  |
| Filter genes | 19.5 ± 0.4 | 0.396 ± 0.050 | 0.530 ± 0.102 | 0.381 ± 0.005 | 4.36 ± 0.01 | 49.4× |
| Normalize total counts | 3.53 ± 0.01 | 0.00634 ± 0.00057 | 0.00715 ± 0.00003 | 0.0119 ± 0.0001 | 4.60 ± 0.02 | 557× |
| Log-transform | 1.41 ± 0.39 | 0.0166 ± 0.0001 | 0.0194 ± 0.0000 | 0.0224 ± 0.0001 | 2.44 ± 0.03 | 85.1× |
| Highly variable genes | 22.4 ± 0.0 | 0.147 ± 0.002 | 0.195 ± 0.002 | 0.201 ± 0.002 | 7.79 ± 0.05 | 152× |
| Subset to highly variable genes | 26.9 ± 0.2 | not timed | not timed | not timed | not timed |  |
| Regress out | 16.8 ± 3.9 | 0.277 ± 0.035 | 0.327 ± 0.049 | 0.298 ± 0.004 | 1.85 ± 0.02 | 60.8× |
| Scale | 13.7 ± 0.2 | 0.0999 ± 0.0001 | 0.114 ± 0.000 | 0.141 ± 0.002 | 0.153 ± 0.001 | 137× |
| PCA | 184 ± 8 | 1.28 ± 0.03 | 1.95 ± 0.02 | 1.86 ± 0.01 | 15.4 ± 0.1 | 143× |
| Neighbors | 60.4 ± 0.5 | 1.27 ± 0.01 | 1.43 ± 0.02 | 1.64 ± 0.01 | 1.84 ± 0.01 | 47.4× |
| UMAP | 544 ± 13 | 2.71 ± 0.01 | 3.04 ± 0.02 | 2.44 ± 0.05 | 2.57 ± 0.11 | 201× |
| Leiden | 724 ± 7 | 1.41 ± 0.02 | 1.70 ± 0.03 | 1.63 ± 0.01 | 1.61 ± 0.03 | 514× |
| t-SNE | 1,479 ± 15 | 15.2 ± 0.0 | 15.9 ± 0.0 | 18.5 ± 0.0 | 18.0 ± 0.1 | 97.4× |
| Diffusion map | 58.9 ± 1.3 | 1.19 ± 0.03 | 1.47 ± 0.05 | 2.40 ± 0.11 | 2.35 ± 0.07 | 49.3× |
| Total, sum of steps | 3,188 ± 9 | 24.3 ± 0.1 | 27.1 ± 0.2 | 29.9 ± 0.1 | 67.5 ± 0.2 | 131× |
| Speedup of the total over CPU |  | 131× | 117× | 107× | 47.2× |  |
| Data loading, not part of the total |  |  |  |  |  |  |
| Read Zarr store | 12.5 ± 7.1 | 12.5 ± 0.2 | 19.2 ± 12.2 | 13.2 ± 0.2 | 6.97 ± 0.41 |  |
| Transfer to GPU | not applicable | 6.42 ± 0.41 | 7.22 ± 0.86 | 6.29 ± 0.47 | 7.84 ± 0.00 |  |

_Garbage collection and the subsetting to highly variable genes were timed as separate steps only in the CPU workflow. Figure 2 groups the steps into quality control (flagging, quality-control metrics, both filters and garbage collection), log-normalization (normalization and log-transformation) and highly variable genes (selection and subsetting)._

## Table 2

**Supplementary Table 2. Runtime of Harmony batch correction**

Median runtime in seconds of five timed runs after two warm-up runs (three timed runs for some workstation baselines). All implementations ran the Harmony2 model on 50 principal components for 10 outer and 4 clustering iterations with convergence checks disabled. rapids-singlecell ran on a single GPU. Server CPU: AMD EPYC 9654. Workstation CPU: AMD Threadripper PRO 9975WX. CPU runs used 8 threads; on the workstation, harmonypy was built from source for Python 3.14.

| Dataset | Implementation | Hardware | Median runtime (s) | Speedup over harmonypy, server CPU | Speedup over harmonypy, workstation CPU |
|---|---|---|---|---|---|
| 213,082 cells | rapids-singlecell | B200 | 0.313 | 151× | 83.7× |
|  | rapids-singlecell | H200 | 0.344 | 138× | 76.2× |
|  | rapids-singlecell | RTX PRO 6000 BSE | 0.579 | 81.8× | 45.3× |
|  | rapids-singlecell | RTX 5090 | 0.496 | 95.5× | 52.8× |
|  | harmonypy 2.0.2 | Server CPU | 47.4 |  |  |
|  | R harmony 2.0.5 | Server CPU | 131 |  |  |
|  | harmonypy 2.0.2 | Workstation CPU | 26.2 |  |  |
|  | R harmony 2.0.5 | Workstation CPU | 58.4 |  |  |
| 2,432,775 cells | rapids-singlecell | B200 | 0.984 | 1,266× | 623× |
|  | rapids-singlecell | H200 | 1.051 | 1,186× | 583× |
|  | rapids-singlecell | RTX PRO 6000 BSE | 1.577 | 790× | 388× |
|  | rapids-singlecell | RTX 5090 | 1.410 | 884× | 434× |
|  | harmonypy 2.0.2 | Server CPU | 1,246 |  |  |
|  | R harmony 2.0.5 | Server CPU | 1,947 |  |  |
|  | harmonypy 2.0.2 | Workstation CPU | 613 |  |  |
|  | R harmony 2.0.5 | Workstation CPU | 829 |  |  |
| 11,441,407 cells | rapids-singlecell | B200 | 4.909 |  | 534× |
|  | rapids-singlecell | H200 | 4.840 |  | 542× |
|  | rapids-singlecell | RTX PRO 6000 BSE | 5.764 |  | 455× |
|  | rapids-singlecell | RTX 5090 | 5.051 |  | 519× |
|  | harmonypy 2.0.2 | Server CPU | not completed |  |  |
|  | R harmony 2.0.5 | Server CPU | not completed |  |  |
|  | harmonypy 2.0.2 | Workstation CPU | 2,623 |  |  |
|  | R harmony 2.0.5 | Workstation CPU | 4,044 |  |  |

_On 11,441,407 cells, the server CPU runs were stopped at the run limit before two warm-up and five timed runs had completed._

## Table 3

**Supplementary Table 3. Runtime per step of the out-of-core workflows on 11.4 million and 100 million cells**

Runtimes in seconds. GPU columns give the mean ± SD of five timed runs after one warm-up run; the CPU baseline on 11.4 million cells was run once. 11.4 million cells: Scanpy with Dask on an AMD EPYC 9654, and rapids-singlecell with Dask on two GPUs. 100 million cells: rapids-singlecell with Dask on eight B200 GPUs. Normalization and log-transformation are lazy and are executed in the following steps.

|  | 11.4 million cells |  |  |  | 100 million cells |
|---|---|---|---|---|---|
| Step | CPU, single run | 2× B200 | 2× H200 | 2× RTX PRO 6000 BSE | 8× B200 |
| Quality-control metrics | 2,135 | 64.2 ± 0.4 | 69.0 ± 1.2 | 66.6 ± 0.5 | not run |
| Normalize and log-transform | 0.0126 | 0.0100 ± 0.0013 | 0.0118 ± 0.0023 | 0.0106 ± 0.0013 | 0.00743 ± 0.00070 |
| Highly variable genes | 88.0 | 141 ± 0 | 153 ± 1 | 146 ± 1 | 110 ± 0 |
| Subset to highly variable genes | included above | included above | included above | included above | 112 ± 1 |
| Scale | 4.45 | 2.37 ± 0.19 | 2.47 ± 0.13 | 2.37 ± 0.10 | 113 ± 1 |
| PCA | 107 | 11.0 ± 0.2 | 12.5 ± 0.1 | 11.9 ± 0.2 | 2.91 ± 0.41 |
| Compute and collect the PCA embedding on the CPU | included in PCA | included in PCA | included in PCA | included in PCA | 58.5 ± 1.5 |
| Neighbors | 245 | 55.5 ± 1.2 | 59.2 ± 1.6 | 60.4 ± 0.5 | 392 ± 32 |
| UMAP | 19,185 | 31.5 ± 0.1 | 41.2 ± 0.2 | 36.8 ± 0.1 | 238 ± 1 |
| Leiden | 14,070 | 13.0 ± 0.3 | 16.4 ± 0.1 | 16.7 ± 0.1 | 196 ± 1 |
| Total as in the main text | 33,699 | 255 ± 1 | 284 ± 2 | 275 ± 1 | 1,165 ± 34 |
| Speedup over CPU, total as in the main text |  | 132× | 118× | 123× |  |
| Total of all listed steps | 35,834 | 319 ± 1 | 353 ± 3 | 341 ± 1 | 1,223 ± 34 |
| Speedup over CPU, all listed steps |  | 112× | 101× | 105× |  |

_The total in the main text leaves out the quality-control metrics for 11.4 million cells and the computation and collection of the PCA embedding on the CPU for 100 million cells._

_The CPU workflow on 100 million cells failed in all three attempts with a segmentation fault during the neighbor search._

## Table 5

**Supplementary Table 5. Energy and peak memory per benchmark**

Energy per run is the energy of a benchmark divided by its number of runs, warm-up runs included. GPU rows count the GPU board energy plus the CPU package energy of the host; CPU rows count the CPU package energy. The energy ratio divides the energy per CPU run by the energy per GPU run. For the Wilcoxon test, one run comprises both comparisons. CPU: AMD EPYC 9654.

| Workload | Hardware | Energy per run (Wh) | Energy ratio, CPU over GPU | Peak GPU memory (GiB) | Peak host memory (GB) |
|---|---|---|---|---|---|
| Standard workflow, 1 million cells | CPU | 250 |  |  | 124.5 |
|  | B200 | 11.3 | 22.1× | 90.1 | 95.5 |
|  | H200 | 12.1 | 20.6× | 70.8 | 68.8 |
|  | RTX PRO 6000 BSE | 8.38 | 29.8× | 72.0 | 59.4 |
|  | RTX 5090, managed memory | 6.52 | 38.3× | 31.4 | 105.0 |
| Out-of-core workflow, 11.4 million cells | CPU | 2,296 |  |  | 542.1 |
|  | 2× B200 | 91.8 | 25.0× | 131.1 | 131.0 |
|  | 2× H200 | 84.1 | 27.3× | 103.0 | 102.8 |
|  | 2× RTX PRO 6000 BSE | 59.3 | 38.7× | 78.9 | 106.2 |
| Out-of-core workflow, 100 million cells | 8× B200 | 960 |  | 89.3 | 601.7 |
| Energy distance | CPU | 69.4 |  |  | 22.3 |
|  | 2× B200 | 2.50 | 27.8× | 89.5 | 63.8 |
|  | 2× H200 | 2.56 | 27.1× | 70.2 | 27.2 |
|  | 2× RTX PRO 6000 BSE | 1.43 | 48.6× | 47.8 | 38.3 |
| Wilcoxon rank-sum test | CPU | 154 |  |  | 439.2 |
|  | 2× B200 | 3.39 | 45.6× | 89.5 | 324.6 |
|  | 2× H200 | 3.23 | 47.8× | 70.2 | 295.9 |
|  | 2× RTX PRO 6000 BSE | 2.84 | 54.3× | 47.8 | 307.5 |

_Energy was measured per benchmark task. The CPU workflow on 11.4 million cells was run once. No CPU baseline completed on 100 million cells._

## Table 6

**Supplementary Table 6. Runtime of the energy distance and of Wilcoxon rank-sum tests**

Runtimes in seconds, mean ± SD of five timed runs after two warm-up runs, on the PerturbAI whole-brain CRISPR atlas. GPU: rapids-singlecell on two GPUs. CPU: AMD EPYC 9654 with 64 threads, using pertpy 1.3.0 for the energy distance and Scanpy 1.13.0a2 with its illico backend (illico 0.6.0) for the Wilcoxon test. Timings cover the complete function call.

| Test | Implementation | Hardware | Runtime (s) | Speedup over CPU |
|---|---|---|---|---|
| Energy distance to non-targeting cells | pertpy | CPU | 633 ± 26 |  |
|  | rapids-singlecell | 2× B200 | 9.14 ± 0.02 | 69.2× |
|  | rapids-singlecell | 2× H200 | 9.45 ± 0.01 | 67.0× |
|  | rapids-singlecell | 2× RTX PRO 6000 BSE | 6.97 ± 0.04 | 90.7× |
| Wilcoxon test, each perturbation against non-targeting cells | Scanpy with illico | CPU | 1,187 ± 163 |  |
|  | rapids-singlecell | 2× B200 | 5.16 ± 0.04 | 230× |
|  | rapids-singlecell | 2× H200 | 6.29 ± 0.24 | 189× |
|  | rapids-singlecell | 2× RTX PRO 6000 BSE | 6.27 ± 0.03 | 189× |
| Wilcoxon test, each perturbation against all other cells | Scanpy with illico | CPU | 1,288 ± 309 |  |
|  | rapids-singlecell | 2× B200 | 6.86 ± 0.36 | 188× |
|  | rapids-singlecell | 2× H200 | 7.66 ± 0.21 | 168× |
|  | rapids-singlecell | 2× RTX PRO 6000 BSE | 7.99 ± 0.21 | 161× |

_The CPU timing of the Wilcoxon test covers the complete Scanpy call, including result assembly; calling illico directly is faster and was not benchmarked._

## Run totals

| Sum of step runtimes per run (s) | Hardware | Run 2 | Run 3 | Run 4 | Run 5 | Run 6 | Mean (s) | SD (s) | Display format | Mean ± SD (s) |
|---|---|---|---|---|---|---|---|---|---|---|
| 1M cells, all analysis steps | CPU, AMD EPYC 9654 | 3,178.97 | 3,201.10 | 3,186.90 | 3,193.35 | 3,179.33 | 3,187.93 | 9.46 | #,##0 | 3,188 ± 9 |
| 1M cells, all analysis steps | B200 | 24.38 | 24.19 | 24.30 | 24.24 | 24.52 | 24.33 | 0.13 | 0.0 | 24.3 ± 0.1 |
| 1M cells, all analysis steps | H200 | 27.19 | 26.90 | 27.42 | 27.19 | 27.02 | 27.14 | 0.20 | 0.0 | 27.1 ± 0.2 |
| 1M cells, all analysis steps | RTX PRO 6000 BSE | 30.05 | 29.91 | 29.84 | 29.77 | 30.03 | 29.92 | 0.12 | 0.0 | 29.9 ± 0.1 |
| 1M cells, all analysis steps | RTX 5090, managed memory | 67.64 | 67.22 | 67.39 | 67.51 | 67.73 | 67.50 | 0.20 | 0.0 | 67.5 ± 0.2 |
| 11.4M cells, steps without quality-control metrics | CPU, AMD EPYC 9654, single run | 33,699.46 |  |  |  |  | 33,699.46 |  | #,##0 | 33,699 |
| 11.4M cells, steps without quality-control metrics | 2× B200 | 253.51 | 255.85 | 256.36 | 253.52 | 253.37 | 254.52 | 1.46 | #,##0 | 255 ± 1 |
| 11.4M cells, steps without quality-control metrics | 2× H200 | 287.31 | 284.27 | 283.30 | 283.07 | 283.98 | 284.39 | 1.71 | #,##0 | 284 ± 2 |
| 11.4M cells, steps without quality-control metrics | 2× RTX PRO 6000 BSE | 273.85 | 275.43 | 274.88 | 275.14 | 273.81 | 274.62 | 0.75 | #,##0 | 275 ± 1 |
| 11.4M cells, all listed steps | CPU, AMD EPYC 9654, single run | 35,834.46 |  |  |  |  | 35,834.46 |  | #,##0 | 35,834 |
| 11.4M cells, all listed steps | 2× B200 | 317.51 | 319.85 | 320.36 | 318.52 | 317.37 | 318.72 | 1.35 | #,##0 | 319 ± 1 |
| 11.4M cells, all listed steps | 2× H200 | 358.31 | 353.27 | 352.30 | 351.07 | 351.98 | 353.39 | 2.86 | #,##0 | 353 ± 3 |
| 11.4M cells, all listed steps | 2× RTX PRO 6000 BSE | 340.85 | 341.43 | 341.88 | 342.14 | 339.81 | 341.22 | 0.93 | #,##0 | 341 ± 1 |
| 100M cells, steps without computing and collecting the PCA embedding | 8× B200 | 1,172.03 | 1,148.33 | 1,142.23 | 1,139.92 | 1,222.09 | 1,164.92 | 34.40 | #,##0 | 1,165 ± 34 |
| 100M cells, all listed steps | 8× B200 | 1,228.83 | 1,208.33 | 1,202.23 | 1,197.42 | 1,280.39 | 1,223.44 | 34.01 | #,##0 | 1,223 ± 34 |

## Workflow runs

182 rows: see [`tables/workflow_runs.csv`](tables/workflow_runs.csv).

## Script runs

99 rows: see [`tables/script_runs.csv`](tables/script_runs.csv).
