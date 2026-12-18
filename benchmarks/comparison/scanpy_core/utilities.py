from __future__ import annotations

import numpy as np
import rapids_singlecell as rsc
import scanpy as sc

from benchmarks.comparison.arrays import capture
from benchmarks.comparison.report import write_report

METHOD = "scanpy_core_utilities"

adata = sc.datasets.pbmc3k()
sc.pp.filter_genes(adata, min_cells=3)

# flag_gene_family: scanpy has no equivalent, so the reference is the plain pandas
# expression the function documents (a boolean column in `.var`).
cpu, gpu = adata.copy(), adata.copy()
cpu.var["MT"] = cpu.var_names.str.startswith("MT-")
rsc.get.anndata_to_GPU(gpu)
rsc.pp.flag_gene_family(gpu, gene_family_name="MT", gene_family_prefix="MT-")
capture(METHOD, "flag_gene_family.prefix", reference=cpu.var["MT"].to_numpy(), candidate=gpu.var["MT"].to_numpy())

genes = list(adata.var_names[:50])
cpu.var["listed"] = cpu.var_names.isin(genes)
rsc.pp.flag_gene_family(gpu, gene_family_name="listed", gene_list=genes)
capture(METHOD, "flag_gene_family.list", reference=cpu.var["listed"].to_numpy(), candidate=gpu.var["listed"].to_numpy())

# filter_highly_variable: subset to the genes `highly_variable_genes` selected. The selection
# is computed once with scanpy and shared, so only the subsetting is being compared.
normalized = adata.copy()
sc.pp.normalize_total(normalized, target_sum=1e4)
sc.pp.log1p(normalized)
sc.pp.highly_variable_genes(normalized, n_top_genes=2000, flavor="seurat")
reference = normalized[:, normalized.var["highly_variable"]].copy()
candidate = normalized.copy()
rsc.get.anndata_to_GPU(candidate)
rsc.pp.filter_highly_variable(candidate)
capture(
    METHOD,
    "filter_highly_variable.var_names",
    reference=np.asarray(reference.var_names),
    candidate=np.asarray(candidate.var_names),
)
capture(
    METHOD,
    "filter_highly_variable.X",
    reference=reference.X,
    candidate=rsc.get.X_to_CPU(candidate.X),
)

# normalize_shifted_clr with a fixed alpha. The reference is the transform as published
# (Booeshaghi & Pachter 2022) written out in NumPy float64: log1p(4*alpha*x), centred per
# cell. Estimating alpha (`alpha=None`) is not compared: there is no reference for the estimator here.
ALPHA = 0.1
subset = reference.copy()
counts = adata[:, subset.var_names].X
counts = counts.toarray().astype(np.float64) if hasattr(counts, "toarray") else np.asarray(counts, dtype=np.float64)
logged = np.log1p(4.0 * ALPHA * counts)
expected = logged - logged.mean(axis=1, keepdims=True)
raw = adata[:, subset.var_names].copy()
rsc.get.anndata_to_GPU(raw)
rsc.pp.normalize_shifted_clr(raw, alpha=ALPHA)
capture(METHOD, "normalize_shifted_clr.X", reference=expected, candidate=np.asarray(rsc.get.X_to_CPU(raw.X)))

write_report(METHOD, "scanpy.datasets.pbmc3k", [], shape=adata.shape)
