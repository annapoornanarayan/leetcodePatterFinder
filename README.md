# Coding Practice Pattern Finder

## Overview

Coding Practice Pattern Finder is a local web app for finding LeetCode practice problems grouped by algorithmic pattern. Enter a problem number, title, or statement to see up to 10 recommendations. This is useful when practicing a technique, though the text-based model can confuse a problem's wording with its underlying solution pattern.

## Retrieval and implementation

The app implements one retrieval approach: a word-count vectorizer and a scikit-learn `MultinomialNB` classifier. It predicts a pattern from problem text, then scores each candidate by the probability assigned to that candidate's stored pattern:

`score(candidate, query) = P(candidate pattern | query text)`

The classifier uses English stop-word removal, additive smoothing `alpha=1.0`, and a uniform class prior. Known problem numbers and exact titles instead use the dataset's curated pattern label directly. Recommendations are sorted by pattern probability; problems with the same pattern can therefore tie.

TF-IDF, BM25, text embeddings, and hybrid ranking were proposed but are not implemented. The app is a Flask backend with an HTML/CSS/JavaScript interface. Flask loads `data/problems.jsonl` and trains the classifier at startup; the browser sends searches to `/search`. See `app.py`, `src/naive_bayes.py`, `templates/index.html`, and `static/script.js`.

## Dataset

The checked-in dataset contains 420 LeetCode problems in 18 NeetCode pattern categories. Problem statement text is derived from [doocs/leetcode](https://github.com/doocs/leetcode) (the dataset builder identifies this source as CC BY-SA 4.0); pattern and difficulty metadata come from [neetcode-gh/leetcode](https://github.com/neetcode-gh/leetcode). `src/build_dataset.py` parses titles, tags, statements, constraints, and full text, normalizes HTML and whitespace, skips the `JavaScript` practice category, and writes JSONL and CSV data. The app uses the checked-in JSONL file and does not need to download data at launch.

## Getting started

Prerequisites: Python 3 and pip. A clean installation was tested with Python 3.14.7; the app was also run in the repository's Python 3.15.0 environment. Dependency versions are not pinned. No environment variables are required. Run these commands from a macOS/Linux terminal:

```bash
git clone --branch frontend --single-branch https://github.com/annapoornanarayan/leetcodePatterFinder.git
cd leetcodePatterFinder
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python -m flask --app app run --host 127.0.0.1 --port 5001
```

Open [http://127.0.0.1:5001](http://127.0.0.1:5001). Keep the server running in the terminal while using the app. If port 5001 is already occupied, replace it in the command with another available port and open that port in the browser. The checked-in `data/problems.jsonl` is required; the raw files are only needed to rebuild the dataset.

`requests` is included for the optional statement-fetching script, `fetch_statements.py`. It is not needed by the running app.

## How to use

1. Enter a dataset problem's exact number or title, or paste problem text, then select **Find Similar Problems**.
2. Read the identified pattern. Exact number/title matches use the curated label; other text is classified by Naive Bayes and displays its predicted confidence.
3. Review up to 10 recommendations. Use the difficulty menu to filter those results, and select a title to open its LeetCode page.

For example, `Two Sum` returns **Arrays & Hashing**, `3` returns **Sliding Window**, and `Valid Parentheses` returns **Stack**. A number not present in the dataset and an empty query produce an error message. Free-text predictions are less reliable than known-problem lookups and may include the source problem in the recommendations.

## Evaluation

Run the evaluation from the repository root:

```bash
python src/evaluate.py
```

It uses five-fold stratified cross-validation, with each dataset problem used once as a query. A result is relevant when its NeetCode pattern matches the query's pattern. The implemented metrics are macro-averaged nDCG@10 and Precision@10; Recall@K is not implemented. The script writes `eval_output.txt` (ignored by Git). A local run on the checked-in data produced nDCG@10 **0.4476** and Precision@10 **0.4431**. Only Naive Bayes is evaluated, so there is no comparison between retrieval methods.

## Software Usage Tutorial (Media Space)

https://mediaspace.illinois.edu/media/t/1_rmk7t0fw

## Repository structure

- `app.py` — Flask routes and model initialization.
- `src/naive_bayes.py` — classifier, query logic, qrels, and evaluation metrics.
- `src/evaluate.py` — cross-validation evaluation runner.
- `src/build_dataset.py` — dataset preprocessing and JSONL/CSV generation.
- `data/problems.jsonl`, `data/problems.csv` — processed dataset.
- `raw/neetcode.json`, `raw/md/` — pattern metadata and source problem statements.
- `templates/`, `static/` — web interface.

## Team

| Name | NetID |
|---|---|
| Annapoorna Narayan | an77 |
| Prisha Singh | psing7 |
| Emilia Borovic | eboro2 |
| Naeshya Prabakar | naeshya2 |
| Kinjal Tank | ktank4 |

Project coordinator: Emilia Borovic (eboro2).
