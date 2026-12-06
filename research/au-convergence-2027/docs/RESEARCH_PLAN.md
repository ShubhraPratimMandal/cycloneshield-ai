# Research Plan

## Working title
Intelligent Network Intrusion Detection Using Machine Learning: A Comparative and Imbalance-Aware Evaluation

## Research question
How do selected supervised classifiers compare when identifying benign and malicious network traffic in CIC-IDS2017, particularly on minority attack classes?

## Objectives
1. Build a reproducible preprocessing and evaluation pipeline for CIC-IDS2017.
2. Compare Decision Tree, Random Forest, Logistic Regression and Histogram Gradient Boosting.
3. Report accuracy alongside macro-averaged precision, recall and F1, weighted F1, and class-wise results.
4. Audit data cleaning, split strategy and possible sources of leakage.
5. Discuss the limits of benchmark performance and generalization beyond the dataset.

## Hypotheses (to be tested, not assumed)
- H1: Tree-based models will show different class-wise trade-offs from Logistic Regression.
- H2: Overall accuracy may hide poor recall on minority classes.
- H3: Macro-F1 will provide a more informative view of minority-class performance than accuracy alone.

## Data and protocol
Primary dataset: CIC-IDS2017, obtained from the Canadian Institute for Cybersecurity.
Use the official dataset documentation to identify files, labels, and known caveats. Preserve a record of file names and checksums. Do not upload the raw dataset to GitHub.

Initial protocol: concatenate selected CSVs, normalize column names, convert invalid numeric values to missing, remove identifier-like columns, use a fixed random seed and stratified holdout split, and fit all preprocessing within sklearn pipelines on training data only.

## Required additional validation
- Check duplicate and near-duplicate flows across train/test partitions.
- Investigate chronological or day-based split to estimate temporal generalization.
- Review whether source/destination identifiers or other fields create target leakage.
- Consider repeated cross-validation where computationally feasible.
- Verify every class has sufficient support for the chosen split.
- Add independent dataset validation only after the primary protocol is stable.

## Reporting
Record dataset version, selected files, row counts, label distribution, excluded columns, preprocessing, random seed, package versions and all metrics. Report per-class precision, recall and F1, confusion matrices, training time and limitations.

## Ethics and integrity
No fabricated results. No unsupported claims of novelty, accuracy, publication, or indexing. Cite dataset and prior literature accurately. Follow current conference AI-disclosure and authorship rules. The human author remains responsible for understanding, validating and approving the work.
