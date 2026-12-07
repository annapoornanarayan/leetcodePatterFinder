"""
Evaluate the Naive Bayes method

Every problem takes a turn as the query, and the top 10 other problems are returned
using 5-fold cross-validation, so the model never trained on the query.
A result is relevant if it has the same NeetCode pattern as the query.
"""

from naive_bayes import ALPHA, NUM_FOLDS, USE_PRIOR
from naive_bayes import load_problems, load_qrels, search, compute_ndcg, compute_precision

problems = load_problems("data/problems.jsonl")
qrels = load_qrels(problems)

search_results = search(problems, top_k=10)
ndcg = compute_ndcg(search_results, qrels, k=10)
precision = compute_precision(search_results, qrels, k=10)

with open("eval_output.txt", "w") as file:
    file.write(f"Naive Bayes (alpha = {ALPHA}, uniform prior = {not USE_PRIOR}, {NUM_FOLDS}-fold cross-validation):\n")
    file.write(f"ndcg = {ndcg}\nprecision = {precision}\n")
print(f"Naive Bayes:  nDCG@10 = {ndcg:.4f}   P@10 = {precision:.4f}")

