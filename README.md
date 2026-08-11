# Benchmarking TabTransformer and Tabular/Deep-Tabular Models on Clinical-Transcriptomic Prediction Tasks

This repository implements and benchmarks **TabTransformer**, **FT-Transformer**, a **supervised SAINT-style model**, **TabNet**, and seven classical/GBM/linear baselines on three independent, heterogeneous clinical-transcriptomic classification tasks (three GEO cohorts, three different endpoints). Each cohort is run through a **leakage-safe, fold-local feature-selection and hyperparameter-tuning pipeline** with repeated cross-validation and paired statistical comparisons between models.

The project originated as a single-cohort (GSE164641) Georgetown University M.S. Biostatistics practicum. It has since been extended into a three-cohort empirical benchmarking study; the original practicum scope is retained here only as historical context, not as the current framing of the repository.

## Datasets and Tasks

| GSE ID | Task | Endpoint |
|---|---|---|
| **GSE164641** | Breast-cancer risk classification | Binary "High" vs. "Average" breast-cancer risk (`target` column), from RNA-seq gene expression plus clinical/demographic variables (age, BMI, reproductive history, BRCA1/2 status, family history, race/ethnicity, menopausal status). Samples are independent (no repeated-measures structure). |
| **GSE95640** | Paired longitudinal DiOGenes adipose-tissue classification | Binary classification of **baseline vs. after-8-week-low-calorie-diet (LCD)** adipose-tissue transcriptome. 191 subjects each contributed two paired samples (382 total). Pairing is derived from the GEO supplementary file `GSE95640_sample_cid12.tsv` into a `subject_pair_id` (a GEO-derived pairing key, not a verified original participant ID) and enforced with **group-aware, subject-pair-aware splitting** (`StratifiedGroupKFold`) throughout, so no pair ever spans train/test or crosses CV folds. Note: the tsv's own header text follows the published DiOGenes CID nomenclature for a different, longer multi-phase protocol and is inconsistent with the series-matrix `time` labels actually used to define the endpoint here — see the detailed discussion in `code/GSE95640/feature_description.ipynb` and `code/GSE95640/model_training_cv.ipynb`. |
| **GSE240671** | Sentinel lymph-node status classification | Binary **sentinel lymph-node (SLN) status** ("yes"/SLN-positive vs. "no"/SLN-negative; `sentinel_lymph_node` column) in a neoadjuvant-chemotherapy breast-cancer cohort, from gene expression plus clinical variables. Several available clinical columns (e.g. `rcb_category`, `nac_category`, `nac_herceptin_binary`) describe chemotherapy exposure/response and are candidate **input** features, screened by the same per-fold selection as every other clinical column — they are not, and must not be read as, the prediction target. |

## Repository Structure

```
data/
  GSE164641/    # inputs for GSE164641 (raw counts, series matrix, master dataframe, train/test splits)
  GSE95640/     # inputs for GSE95640 (incl. GSE95640_sample_cid12.tsv, tracked in git)
  GSE240671/    # inputs for GSE240671
  reference/    # shared reference data (Human.GRCh38.p13.annot.tsv)

code/
  common/       # shared path-resolution helper (paths.py) used by every notebook
  GSE164641/    # feature_description.ipynb, model_training_cv.ipynb
  GSE95640/     # feature_description.ipynb, model_training_cv.ipynb
  GSE240671/    # feature_description.ipynb, model_training_cv.ipynb

output/
  GSE164641/    # per-dataset results: metrics, hyperparameters, figures
  GSE95640/
  GSE240671/

docs/
  legacy/       # archived pre-refactor notebooks and superseded output snapshots
```

Every notebook resolves the repository root at startup (via a small
`_ensure_repo_root_cwd()` bootstrap + `code/common/paths.py`) and reads/writes
under `data/<GSE_ID>/` and `output/<GSE_ID>/`, regardless of the directory the
Jupyter kernel was started from.

## Model Families

Each cohort's `model_training_cv.ipynb` benchmarks the same 11 model families:

| Model | Type |
|---|---|
| Logistic Regression | Linear baseline |
| L1 Logistic Regression (LASSO) | Linear, L1-regularized |
| Random Forest | Tree-based ensemble |
| XGBoost | Gradient-boosted trees |
| LightGBM | Gradient-boosted trees |
| CatBoost | Gradient-boosted trees |
| MLP | Feed-forward neural network |
| **TabTransformer** | Transformer-based tabular model ([lucidrains/tab-transformer-pytorch](https://github.com/lucidrains/tab-transformer-pytorch)) |
| **FT-Transformer** | Transformer-based tabular model (feature tokenizer + Transformer encoder; in-repo implementation) |
| **SAINT** (supervised) | Transformer-based tabular model with row (self-) and column (inter-sample) attention (in-repo implementation) |
| **TabNet** | Sequential attention-based tabular model ([pytorch-tabnet](https://github.com/dreamquark-ai/tabnet)) |

Where both gene-expression and clinical features pass fold-local selection, models are trained on continuous-only, categorical-only (TabTransformer only, as an ablation), and combined feature sets; where a cohort's clinical variables never pass selection in a given fold (this occurs for GSE95640), only continuous-feature models are trained for that fold.

## Evaluation Methodology

- **Outer loop:** 5 independent repeats × 5-fold cross-validation (25 fold evaluations total), stratified on the target. For GSE95640, folds are additionally **group-aware** (`StratifiedGroupKFold` on `subject_pair_id`) so paired samples never split across train/test or across folds.
- **Fold-local feature selection:** for every outer-training fold, DESeq2 is refit on that fold's training samples only (gene selection: `padj < 0.05` and `|log2FC| > 1`), and clinical/categorical variables are screened by a per-fold chi-squared test (`p < 0.05`) against that fold's training labels. No feature selection is ever performed on data outside the current fold's training split.
- **Fold-local hyperparameter tuning:** every outer-training fold also runs its own independent hyperparameter search (6 candidate configurations per model family, the same budget across all 11 families) before that fold's models are trained and scored — tuning never sees that fold's held-out evaluation data.
  - The 7 classical/linear/GBM/MLP families (Logistic Regression, LASSO, Random Forest, XGBoost, LightGBM, CatBoost, MLP) are tuned via randomized search with a genuine **inner 3-fold cross-validation** (`StratifiedKFold`, or `StratifiedGroupKFold` for GSE95640).
  - The 4 deep-learning families (TabTransformer, FT-Transformer, SAINT, TabNet) are **not** tuned with inner k-fold CV; each candidate configuration is instead trained with early stopping against a single held-out validation split (group-aware for GSE95640), which is standard practice for early-stopping-based deep models and keeps the per-fold tuning budget computationally tractable.
- **Once-only tuning pass:** a separate, single hyperparameter search (same budget/mechanism as above) is run once on the full 80% training pool and used **only** for the final model evaluated on the untouched 20% holdout set — it has no influence on the repeated-CV performance estimate.
- **Final holdout:** all 11 model families are refit on the full 80% training pool (using that once-only tuning pass's hyperparameters) and evaluated exactly once on the untouched 20% holdout set.

## Metrics

Every model/fold evaluation is scored on a common metric set: **ROC-AUC, PR-AUC, Balanced Accuracy, MCC, Sensitivity, Specificity, Precision, Recall, F1 (positive class), and Macro F1** — identical across all three cohorts. Repeated-CV results are summarized both pooled (mean/std over all 25 fold evaluations) and at the repeat level (mean/std across the 5 repeats). Final-holdout ROC-AUC and PR-AUC additionally include bootstrap 95% confidence intervals.

Pairwise statistical comparisons of each model's repeated-CV AUC against a TabTransformer reference (within each feature-set family) use a **Nadeau-Bengio corrected paired t-test** and a **Wilcoxon signed-rank test**, with **Holm-Bonferroni** correction applied across comparisons — confirmed present in the `*_cv_statistical_comparison.csv` output for all three cohorts.

## TabTransformer Architecture Note

In the TabTransformer implementation used here, **only categorical variables pass through the Transformer's self-attention blocks**; continuous (gene-expression) variables are normalized and **concatenated after** the Transformer, immediately before the final MLP head. Attention is therefore computed only over categorical-feature tokens — it does not attend over, and should not be interpreted as learning, gene-gene or clinical-gene interactions. FT-Transformer and the SAINT-style model used here (in-repo implementations) do tokenize continuous features into the attention sequence; TabTransformer's continuous-feature bypass is specific to that architecture.

## Results and Outputs

All results are written under `output/<GSE_ID>/` by that cohort's `model_training_cv.ipynb` (e.g. `output/GSE164641/`, `output/GSE95640/`, `output/GSE240671/`); `feature_description.ipynb` additionally writes cohort-level QC figures (PCA, volcano plot, DEG clustermap) to the same directory. Filenames below are representative patterns (`<GSE>` = the cohort's GEO accession), not an exhaustive listing:

| Artifact | Representative filename |
|---|---|
| Pooled CV AUC summary | `<GSE>_cv_auc_summary.csv` |
| Repeat-level CV AUC summary | `<GSE>_cv_auc_summary_repeat_level.csv` |
| Classification reports (macro / weighted, pooled) | `<GSE>_cv_classification_report_macro.csv`, `_weighted.csv` |
| Per-outer-fold selected hyperparameters (all 25 folds × 11 model families) | `<GSE>_per_fold_hyperparameters.json` |
| Paired statistical comparisons (Nadeau-Bengio / Wilcoxon / Holm-Bonferroni) | `<GSE>_cv_statistical_comparison.csv` |
| Final holdout performance with 95% CIs | `<GSE>_final_holdout_performance_with_CIs.csv` |
| ROC curves (continuous-only, TabTransformer ablation, combined) | `<GSE>_cv_roc_only_continuous.png`, `_cv_roc_tt_internal.png`, `_cv_roc_combined.png` |
| Deep-model training/validation loss curves | `<GSE>_tabtransformer_loss_curve.png`, `_ft-transformer_loss_curve.png`, `_saint_loss_curve.png` |

Model performance varies by cohort, endpoint, and feature-set availability; no architecture (including TabTransformer) shows a universal advantage across all three cohorts in these results, and none should be assumed a priori. See the CSVs above for exact numerical results per cohort.

### Classification Report Interpretation
- **Macro average:** treats all classes equally, regardless of sample count.
- **Weighted average:** adjusts scores according to class frequencies.

## Reproducibility / Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

For each cohort, run `code/<GSE_ID>/feature_description.ipynb` first (produces the derived inputs under `data/<GSE_ID>/`, plus QC figures under `output/<GSE_ID>/`), then `code/<GSE_ID>/model_training_cv.ipynb` (the full repeated-CV benchmark). Both notebooks locate the repository root automatically regardless of the working directory the Jupyter kernel starts in.

`code/GSE164641/feature_description.ipynb`'s first cell is marked in its own comments as reference-only (it depends on an external `mygene` ID-mapping step) — the master dataframe it would produce is already present under `data/GSE164641/`, so the notebook's execution in practice starts from its second cell.

The full 5×5 repeated-CV benchmark is compute-intensive by design (11 model families × up to 3 feature-set variants × 25 fold evaluations, each preceded by its own DESeq2 refit and independent hyperparameter search) and can take several hours per cohort.
