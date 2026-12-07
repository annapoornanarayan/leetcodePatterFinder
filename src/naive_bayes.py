"""
LeetCode pattern retrieval with Naive Bayes

Idea:
  We train a Naive Bayes classifier to learn which words show up in each pattern
  For a query problem, Naive Bayes gives the probability of each pattern, 
  and we rank the other problems by how likely their pattern is for the query.

Evaluation (same as the CS 410 MPs):
  - Every problem takes a turn as the query; the top 10 other problems are returned.
  - qrels: a result is relevant if it has the same NeetCode pattern as the query.
  - Scored with compute_ndcg (adapted from MP1) and compute_precision (from MP1).
  - 5-fold cross-validation: each problem is scored by a model that was trained
    on the other problems, so it never sees the answer.
"""

import json
import warnings

import numpy as np
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.model_selection import StratifiedKFold
from sklearn.naive_bayes import MultinomialNB


warnings.filterwarnings("ignore", message="The least populated class")

NUM_FOLDS = 5
ALPHA = 1.0
USE_PRIOR = False


def load_problems(path):
    problems = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            problems.append(json.loads(line))
    return problems


def load_qrels(problems):
    #format- {query_id: {doc_id: 1}}
    qrels = {}
    for query in problems:
        qid = str(query["id"])
        qrels[qid] = {}
        for doc in problems:
            if doc["id"] != query["id"] and doc["pattern"] == query["pattern"]:
                qrels[qid][str(doc["id"])] = 1
    return qrels


def train_classifier(texts, labels):
    """Count the words in each problem and train Naive Bayes on the counts."""
    vectorizer = CountVectorizer(stop_words="english")
    counts = vectorizer.fit_transform(texts)
    model = MultinomialNB(alpha=ALPHA, fit_prior=USE_PRIOR)
    model.fit(counts, labels)
    return vectorizer, model


def pattern_probabilities(vectorizer, model, text):
    """Return {pattern: probability} for one problem text."""
    counts = vectorizer.transform([text])
    probs = model.predict_proba(counts)[0]

    # model.classes_ is the list of patterns
    # probs is the list of their probabilities
    result = {}
    for i in range(len(model.classes_)):
        pattern = model.classes_[i]
        result[pattern] = probs[i]
    return result


def get_score(candidate):
    """Used for sorting: candidate looks like (problem or problem_id, score), so return the score."""
    return candidate[1]


def search(problems, top_k=10):
    """
    Use every problem as a query. Score each other problem by the probability
    of its pattern, using a model trained without the query (cross-validation).
    """
    statements = []
    patterns = []
    for problem in problems:
        statements.append(problem["statement"])
        patterns.append(problem["pattern"])

    top_matches = {}   # query id -> its top k (problem_id, score) pairs

    # split the problems into NUM_FOLDS groups, each with the same mix of patterns
    folds = StratifiedKFold(n_splits=NUM_FOLDS, shuffle=True, random_state=0)
 
    #train_positions = problems to learn from, query_positions = problems to test as queries
    for train_positions, query_positions in folds.split(statements, patterns):

        #train a model on the training problems
        train_statements = []
        train_patterns = []
        for pos in train_positions:
            train_statements.append(statements[pos])
            train_patterns.append(patterns[pos])
        vectorizer, model = train_classifier(train_statements, train_patterns)

        #use each test problem as a query
        for query_pos in query_positions:
            query_id = str(problems[query_pos]["id"])
            pattern_probs = pattern_probabilities(vectorizer, model, statements[query_pos])

            # score every other problem by the probability of ITS pattern
            candidates = []
            for other_pos in range(len(problems)):
                if other_pos == query_pos:
                    continue   # don't return the query itself
                other_id = str(problems[other_pos]["id"])
                other_pattern = patterns[other_pos]
                if other_pattern in pattern_probs:
                    score = pattern_probs[other_pattern]
                else:
                    score = 0   # safety check: a pattern the model never saw in training
                candidates.append((other_id, score))

            #highest score first, keep the top k
            candidates.sort(key=get_score, reverse=True)
            top_matches[query_id] = candidates[:top_k]

    return top_matches


def dcg(relevances, k):
    total = 0
    for position in range(1, min(k, len(relevances)) + 1):   # position 1 = top result
        relevance = relevances[position - 1]
        total += relevance / np.log2(position + 1)
    return total


def compute_ndcg(results, qrels, k=10):
    ndcg_per_query = []

    for query_id, ranked_results in results.items():
        if query_id not in qrels:
            continue   # no answer key for this query, so skip it
        relevant_ids = qrels[query_id]   # e.g. {'5': 1, '6': 1}

        #mark each returned problem as relevant (1) or not (0), in ranked order
        relevances = []
        for problem_id, score in ranked_results:
            if problem_id in relevant_ids:
                relevances.append(relevant_ids[problem_id])
            else:
                relevances.append(0)

        #actual DCG: how good our ranking is
        actual_dcg = dcg(relevances, k)

        #ideal DCG: the best possible ranking (all relevant problems at the top)
        best_relevances = sorted(relevant_ids.values(), reverse=True)
        ideal_dcg = dcg(best_relevances, k)

        if ideal_dcg == 0:
            print(f"IDCG is 0 for query {query_id}")   # no relevant problems exist
            continue

        #nDCG = actual / ideal, between 0 and 1
        ndcg_per_query.append(actual_dcg / ideal_dcg)

    if len(ndcg_per_query) == 0:
        print("No valid NDCG scores computed")
        return 0.0
    return np.mean(ndcg_per_query)


def compute_precision(results, qrels, k=10):
    p_scores = []
    for qid, query_results in results.items():
        if qid not in qrels:
            # print(f"Query {qid} not found in qrels")
            continue

        num_relevent = 0
        for docid, _ in query_results:
            if qrels[qid].get(docid, 0) != 0:
                num_relevent = num_relevent + 1
        precision = num_relevent / k
        p_scores.append(precision)
    return np.mean(p_scores)
def load_model(path):
    """Load the problems and train Naive Bayes on all of them (no folds needed for the app)."""
    problems = load_problems(path)
    statements = []
    patterns = []
    for problem in problems:
        statements.append(problem["statement"])
        patterns.append(problem["pattern"])
    vectorizer, classifier = train_classifier(statements, patterns)
    return {"problems": problems, "vectorizer": vectorizer, "classifier": classifier}


def find_problem(problems, user_input):
    """If the input is a problem number or an exact title, return that problem. Otherwise None."""
    typed = user_input.strip()
    for problem in problems:
        number_matches = (typed == str(problem["id"]))
        title_matches = (typed.lower() == problem["title"].lower())   # ignore upper/lower case
        if number_matches or title_matches:
            return problem
    return None


def short_info(problem):
    return {
        "id": problem["id"],
        "title": problem["title"],
        "difficulty": problem["difficulty"],
        "pattern": problem["pattern"],
        "url": problem["url"],
    }


def query(model, user_input, k=10):
    """
    The user can type problem name, number or description
    """
    problems = model["problems"]
    if user_input is None:
        typed = ""
    else:
        typed = user_input.strip()
    if typed == "":
        return {"error": "Please type a problem number, title, or description."}

    matched_problem = find_problem(problems, typed)

    if matched_problem is not None:
        # known problem: use its real NeetCode label, no model needed
        if typed.isdigit():
            input_type = "number"
        else:
            input_type = "title"
        predicted_pattern = matched_problem["pattern"]
        pattern_source = "label"
        confidence = 1.0
        pattern_probs = {predicted_pattern: 1.0}

    elif typed.isdigit():
        # a number we don't have
        return {"error": f"Problem {typed} isn't in our dataset. Try pasting its description instead."}

    else:
        # new text: let Naive Bayes predict the pattern
        input_type = "text"
        pattern_probs = pattern_probabilities(model["vectorizer"], model["classifier"], typed)

        # pick the pattern with the highest probability
        predicted_pattern = max(pattern_probs, key=pattern_probs.get)
        pattern_source = "naive_bayes"
        confidence = round(float(pattern_probs[predicted_pattern]), 3)

    #score every other problem by the probability of its pattern
    candidates = []
    for problem in problems:
        if matched_problem is not None and problem["id"] == matched_problem["id"]:
            continue   # don't recommend the problem they typed
        if problem["pattern"] in pattern_probs:
            score = pattern_probs[problem["pattern"]]
        else:
            score = 0
        candidates.append((problem, score))

    #highest score first, keep the top k
    candidates.sort(key=get_score, reverse=True)
    top_results = []
    for problem, score in candidates[:k]:
        top_results.append(short_info(problem))

    if matched_problem is not None:
        matched_info = short_info(matched_problem)
    else:
        matched_info = None

    return {
        "input_type": input_type,
        "matched_problem": matched_info,
        "pattern": predicted_pattern,
        "pattern_source": pattern_source,
        "confidence": confidence,
        "results": top_results,
    }