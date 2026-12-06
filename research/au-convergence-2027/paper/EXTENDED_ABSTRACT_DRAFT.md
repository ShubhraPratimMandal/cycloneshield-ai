# Intelligent Network Intrusion Detection Using Machine Learning: A Comparative and Imbalance-Aware Evaluation

**Submission type:** Work-in-progress proposal  
**Research track:** Cybersecurity, Privacy and Digital Trust  
**Author:** Omit from the anonymized review copy if required by conference double-blind policy.

## Abstract

The increasing complexity of cyber threats creates a need for network intrusion detection approaches that can identify malicious traffic while providing meaningful performance across different attack categories. Machine learning offers a data-driven approach to this problem, but evaluation based only on aggregate accuracy can obscure poor detection of less frequent classes.

This work proposes a reproducible comparative evaluation of supervised machine-learning classifiers for network intrusion detection using the CIC-IDS2017 benchmark dataset. The planned classifiers are Decision Tree, Random Forest, Logistic Regression and Histogram Gradient Boosting. The experimental pipeline will apply documented data cleaning and preprocessing, use stratified training and test partitions, and fit preprocessing transformations only on the training data. Performance will be evaluated using accuracy, macro- and weighted-averaged precision, recall and F1-score, together with class-wise reports and confusion matrices.

The study will specifically examine how class imbalance affects the interpretation of model performance. It will also audit potential sources of data leakage and discuss the limitations of random holdout evaluation for network traffic, including the possibility that related flows may occur in both partitions. A chronological or day-based evaluation and independent benchmark validation will be considered as additional analyses where feasible.

The intended contribution is a transparent and reproducible evaluation protocol that compares algorithmic performance beyond aggregate accuracy and identifies the limitations that must be addressed before deployment-oriented conclusions can be drawn. At this stage, the work is a research proposal; experimental results and conclusions will be added only after the documented experiments have been completed.

**Keywords:** Network intrusion detection; cybersecurity; machine learning; CIC-IDS2017; class imbalance; evaluation; data leakage.

## Research status

Proposal-stage abstract. No model has yet been trained for this study and no experimental performance values are claimed.
