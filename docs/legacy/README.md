# Legacy / archived material

Content here is kept for historical reference only. It is **not** part of the
active pipeline (`code/GSE164641/`, `code/GSE95640/`, `code/GSE240671/`) and
its internal file paths were **not** updated by the 2026-08 repository
reorganization — they still reference the pre-reorg root-level layout and
will not run as-is.

- `root_precursor_notebooks/` — `cross_validation.ipynb` and
  `feature_description.ipynb`, the original single-dataset (GSE164641)
  notebooks that predated the per-dataset `code/GSE164641/`,
  `code/GSE95640/`, `code/GSE240671/` split. Superseded by
  `code/GSE164641/model_training_cv.ipynb` and
  `code/GSE164641/feature_description.ipynb`.
- `output/` — the non-GSE-prefixed `output/*.csv` and `output/*.png` files
  produced by the two precursor notebooks above (last written before the
  per-dataset output naming/prefixing existed).
- `output_2026-07-20_reorg/` — an earlier, intermediate attempt at splitting
  `output/` into per-dataset `figures/` and `tables/` subdirectories
  (commit `75fef0c`, "Major revision"). It was superseded by the current
  GSE-prefixed flat files under `output/<GSE_ID>/` for GSE164641 and
  GSE95640 (the CV/classification-report/ROC/final-holdout results here are
  older duplicates of what now lives in `output/GSE164641/` and
  `output/GSE95640/`). The feature-description QC plots
  (`heatmap_deg_clustermap.png`, `pca_all_genes.png`,
  `pca_significant_genes.png`, `volcano_plot.png`) from this snapshot were
  copied forward into `output/GSE164641/` and `output/GSE95640/` since no
  newer version of those specific plots exists; the GSE240671 results here
  were **moved** (not copied) into `output/GSE240671/`, since that was the
  only existing result set for GSE240671 at reorg time.
