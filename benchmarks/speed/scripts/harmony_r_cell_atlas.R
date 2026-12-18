# Run with: Rscript --vanilla harmony_r_cell_atlas.R. Edit the settings below.
library(harmony)

SCRIPT <- sub("^--file=", "", grep("^--file=", commandArgs(), value = TRUE)[1])
DATA_ROOT <- dirname(dirname(normalizePath(SCRIPT)))
DATA_PATH <- file.path(DATA_ROOT, "zarr")
PYTHON <- Sys.getenv("HARMONY_PYTHON", "python3")
KEY <- "donor_id"
N_PCS <- 50L
N_CORES <- 8L
WARMUPS <- 2L
REPEATS <- 5L
HARMONY <- list(
    theta = 2, sigma = 0.1, lambda = NULL, nclust = 100L,
    max_iter = 10L, early_stop = FALSE, ncores = N_CORES,
    verbose = TRUE, return_object = TRUE,
    .options = harmony_options(
        alpha = 0.2, tau = 0, block.size = 0.05,
        max.iter.cluster = 4L,
        epsilon.cluster = -Inf, epsilon.harmony = -Inf,
        batch.prop.cutoff = 1e-5
    )
)
RhpcBLASctl::omp_set_num_threads(N_CORES)
RhpcBLASctl::blas_set_num_threads(N_CORES)

# Python reads only saved PCs and batch labels; the transfer to R is not timed.
loader <- "
import sys
from pathlib import Path
import anndata as ad
import numpy as np
import pandas as pd
import zarr
path, key, n_pcs, out = sys.argv[1:]
path, n_pcs, out = Path(path), int(n_pcs), Path(out)
group = zarr.open_group(path / 'cell_atlas.zarr', mode='r')
pca = np.load(path / 'zarr_pca.npy', mmap_mode='r')[:, :n_pcs]
labels = ad.io.read_elem(group['obs'][key])
pd.DataFrame({key: labels}).to_csv(out / 'obs.csv', index=False)
np.asarray(pca, dtype='<f8').tofile(out / 'pca.bin')
"
temp_dir <- tempfile("harmony_input_")
dir.create(temp_dir)
stopifnot(system2(PYTHON, c(
    "-c", shQuote(loader), shQuote(DATA_PATH), shQuote(KEY),
    as.character(N_PCS), shQuote(temp_dir)
)) == 0L)
obs <- read.csv(file.path(temp_dir, "obs.csv"), colClasses = "character")
values <- readBin(
    file.path(temp_dir, "pca.bin"), what = double(),
    n = nrow(obs) * N_PCS, size = 8L, endian = "little"
)
stopifnot(length(values) == nrow(obs) * N_PCS)
pca <- matrix(values, ncol = N_PCS, byrow = TRUE)
rm(values)
unlink(temp_dir, recursive = TRUE)

cat("R", as.character(getRversion()), "; harmony", as.character(packageVersion("harmony")), "\n")
cat(nrow(pca), "cells x", ncol(pca), "PCs; key:", KEY, "; batches:", length(unique(obs[[KEY]])), "\n")
cat("Precision: double input/output; default Harmony 2.0.5 native float32. CPU threads:", N_CORES, "\n")
print(HARMONY)
cat("Fixed Harmony rounds; initialization keeps its backend stopping rules.\n")

# Time the public call and corrected output, with loading and cleanup excluded.
times <- numeric(REPEATS)
for (run in seq_len(WARMUPS + REPEATS)) {
    set.seed(0)
    gc(verbose = FALSE)
    start <- proc.time()[["elapsed"]]
    result <- do.call(RunHarmony, c(
        list(data_mat = pca, meta_data = obs, vars_use = KEY), HARMONY
    ))
    corrected <- t(result$getZcorr())
    elapsed <- proc.time()[["elapsed"]] - start
    stopifnot(
        length(result$objective_harmony) == HARMONY$max_iter + 1L,
        length(result$kmeans_rounds) == HARMONY$max_iter,
        all(result$kmeans_rounds == HARMONY$.options$max.iter.cluster),
        identical(dim(corrected), dim(pca))
    )
    rm(result, corrected)
    if (run <= WARMUPS) {
        cat(sprintf("Warmup %d/%d: %.3f s\n", run, WARMUPS, elapsed))
    } else {
        times[run - WARMUPS] <- elapsed
        cat(sprintf("Run %d/%d: %.3f s\n", run - WARMUPS, REPEATS, elapsed))
    }
}
cat(sprintf("Median: %.3f s; range: %.3f–%.3f s\n", median(times), min(times), max(times)))
