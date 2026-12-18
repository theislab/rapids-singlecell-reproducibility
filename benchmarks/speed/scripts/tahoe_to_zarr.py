"""Merge the 14 per-plate h5ad files of Tahoe-100M into one chunked Zarr store.

Run with:
    python tahoe_to_zarr.py <folder with the plate files> [output store]

The input folder holds the public per-plate files
plate1_filt_Vevo_Tahoe100M_WServicesFrom_ParseGigalab.h5ad to plate14_...h5ad.
The output defaults to benchmarks/speed/zarr/tahoe_merged.zarr, the store the
100M benchmark notebooks read. Cells are concatenated on disk, without loading
the expression matrices into memory; obs gains a "plate" column (plate_1 to
plate_14).
"""

from __future__ import annotations

import argparse
from pathlib import Path

from anndata.experimental import concat_on_disk

N_PLATES = 14
PLATE_FILE = "plate{}_filt_Vevo_Tahoe100M_WServicesFrom_ParseGigalab.h5ad"
DEFAULT_OUT = Path(__file__).resolve().parents[1] / "zarr" / "tahoe_merged.zarr"

parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
parser.add_argument("plates", type=Path, help="folder with the 14 plate h5ad files")
parser.add_argument("out", type=Path, nargs="?", default=DEFAULT_OUT)
args = parser.parse_args()

files = {f"plate_{i}": args.plates / PLATE_FILE.format(i) for i in range(1, N_PLATES + 1)}
missing = [str(p) for p in files.values() if not p.is_file()]
if missing:
    parser.error("missing plate files:\n  " + "\n  ".join(missing))

args.out.parent.mkdir(parents=True, exist_ok=True)
concat_on_disk(files, args.out, label="plate")
print(f"Wrote {args.out}")
