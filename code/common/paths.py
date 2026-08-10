"""Shared path constants for the omics-tabtransformer notebooks.

Each dataset notebook adds `code/common` to `sys.path` (see the setup cell
at the top of every notebook) and then does `from paths import ...`, so that
`data/<GSE_ID>/...` and `output/<GSE_ID>/...` locations are resolved the same
way regardless of which directory the Jupyter kernel happened to start in.
"""
from pathlib import Path


def find_repo_root(marker: str = "requirements.txt") -> Path:
    """Walk up from the current working directory until `marker` is found."""
    here = Path.cwd().resolve()
    for candidate in [here, *here.parents]:
        if (candidate / marker).exists():
            return candidate
    raise RuntimeError(f"Could not locate repo root (missing '{marker}') above {here}")


REPO_ROOT = find_repo_root()
DATA_DIR = REPO_ROOT / "data"
REFERENCE_DATA_DIR = DATA_DIR / "reference"
OUTPUT_DIR = REPO_ROOT / "output"


def dataset_data_dir(gse_id: str) -> Path:
    """data/<gse_id>/ input directory for a given GEO accession."""
    return DATA_DIR / gse_id


def dataset_output_dir(gse_id: str) -> Path:
    """output/<gse_id>/ directory for a given GEO accession, created on demand."""
    out = OUTPUT_DIR / gse_id
    out.mkdir(parents=True, exist_ok=True)
    return out
