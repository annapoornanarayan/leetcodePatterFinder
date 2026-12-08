
let allResults = [];

async function searchProblems() {
    const input = document.getElementById("searchInput").value.trim();
    const errorMessage = document.getElementById("errorMessage");
    const resultsSection = document.getElementById("resultsSection");
    const button = document.getElementById("searchButton");

    errorMessage.textContent = "";
    resultsSection.classList.add("hidden");

    if (!input) {
        errorMessage.textContent = "Please enter a problem.";
        return;
    }

    button.disabled = true;
    button.textContent = "Searching...";

    try {
        const response = await fetch("/search", {
            method: "POST",
            headers: {
                "Content-Type": "application/json"
            },
            body: JSON.stringify({ query: input })
        });

        const data = await response.json();

        if (!response.ok || data.error) {
            errorMessage.textContent = data.error || "Search failed.";
            return;
        }

        document.getElementById("patternName").textContent = data.pattern;

        const patternInfo = document.getElementById("patternInfo");

        if (data.pattern_source === "label") {
            patternInfo.textContent = "Classified using NeetCode's curated pattern labels";
        } else {
            patternInfo.textContent =
                "Predicted using Naive Bayes · Confidence: " +
                (data.confidence * 100).toFixed(1) + "%";
        }

        allResults = data.results;
        document.getElementById("difficultyFilter").value = "All";

        filterResults();
        resultsSection.classList.remove("hidden");

        resultsSection.scrollIntoView({
            behavior: "smooth",
            block: "start"
        });

    } catch (error) {
        errorMessage.textContent = "Could not connect to the server.";
        console.error(error);
    } finally {
        button.disabled = false;
        button.innerHTML = "Find Similar Problems <span>→</span>";
    }
}

function filterResults() {
    const selectedDifficulty =
        document.getElementById("difficultyFilter").value;

    const filtered = allResults.filter(problem => {
        return selectedDifficulty === "All" ||
               problem.difficulty.toLowerCase() ===
               selectedDifficulty.toLowerCase();
    });

    document.getElementById("resultsCount").textContent =
        `Showing ${filtered.length} of ${allResults.length} recommendations`;

    const resultsList = document.getElementById("resultsList");
    resultsList.innerHTML = "";

    if (filtered.length === 0) {
        const message = document.createElement("p");
        message.className = "empty-results";
        message.textContent = "No problems match this difficulty.";
        resultsList.appendChild(message);
        return;
    }

    filtered.forEach((problem, index) => {
        const card = document.createElement("div");
        card.className = "problem-card";

        const info = document.createElement("div");
        info.className = "problem-info";

        const link = document.createElement("a");
        link.href = problem.url;
        link.target = "_blank";
        link.rel = "noopener noreferrer";
        link.textContent = `${problem.id}. ${problem.title}`;

        const pattern = document.createElement("span");
        pattern.className = "problem-pattern";
        pattern.textContent = problem.pattern;

        const badge = document.createElement("span");
        badge.className =
            "difficulty-badge " + problem.difficulty.toLowerCase();
        badge.textContent = problem.difficulty;

        info.appendChild(link);
        info.appendChild(pattern);

        card.appendChild(info);
        card.appendChild(badge);

        resultsList.appendChild(card);
    });
}
