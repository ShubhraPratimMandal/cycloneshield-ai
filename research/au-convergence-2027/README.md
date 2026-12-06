# AU Convergence 2027 Research Workspace

**Working title:** Intelligent Network Intrusion Detection Using Machine Learning: A Comparative and Imbalance-Aware Evaluation

**Conference:** AU Convergence 2027 (Adamas University)
**Track:** Cybersecurity, Privacy and Digital Trust
**Status:** Work in progress. No experimental results are claimed.

## Objective
Build a reproducible benchmark comparing supervised classifiers for network intrusion detection, emphasizing per-class performance, class imbalance, prevention of data leakage, and transparent reporting.

## Dataset
Use CIC-IDS2017 from the Canadian Institute for Cybersecurity. Obtain it from the official source, review its documentation and terms, and do not commit raw data to Git.

Expected layout: `data/raw/cicids2017/*.csv`

## Quick start

Python 3.10 or later is recommended.

```bash
python -m venv .venv
# Windows: .venv\\Scripts\\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python -m src.train --data-dir data/raw/cicids2017 --output-dir outputs
```

Metrics are generated only by running the experiment on the dataset. No fabricated metrics are included.

## Integrity requirements
- Never report a metric unless it comes from a recorded experiment.
- Record dataset version, input files, random seed, software versions and preprocessing.
- Fit preprocessing only on training data.
- Avoid data leakage and disclose limitations.
- Check the conference's current submission rules, anonymization requirements and generative-AI disclosure policy.

## Author
Shubhra Pratim Mandal  
School of Engineering & Technology, Adamas University, India

For double-blind review, remove identifying information from the review manuscript when required.