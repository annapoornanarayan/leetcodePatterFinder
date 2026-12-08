
from flask import Flask, render_template, request, jsonify
from src.naive_bayes import load_model, query

app = Flask(__name__)

# Load the model once when the server starts
model = load_model("data/problems.jsonl")


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/search", methods=["POST"])
def search():
    data = request.get_json(silent=True) or {}
    user_input = data.get("query", "")

    if not isinstance(user_input, str):
        return jsonify({"error": "Invalid search input."}), 400

    results = query(model, user_input, k=10)

    if "error" in results:
        return jsonify(results), 400

    return jsonify(results)


if __name__ == "__main__":
    app.run(debug=True)
