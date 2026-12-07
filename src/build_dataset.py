"""
populates data directory

Data sources
- Problem statements: [doocs/leetcode](https://github.com/doocs/leetcode), licensed under CC BY-SA 4.0. The text in data/ is derived from it and shared under the same license.
- Pattern labels, difficulty and NeetCode 150 / Blind 75 flags: [neetcode-gh/leetcode](https://github.com/neetcode-gh/leetcode) (.problemSiteData.json)
- The problems themselves are from LeetCode.
Outputs:
  - problems.jsonl : one problem per line (main file)
  - problems.csv   : the same data for spreadsheets
"""

import csv
import html
import json
import os
import re

from bs4 import BeautifulSoup

# NeetCode's "JavaScript" problems practice language features, not an
# algorithm pattern, so they are left out of the dataset.
SKIP_PATTERNS = {"JavaScript"}

def read_tags(markdown):
    """LeetCode's topic tags are listed in the header between the first two '---' lines."""
    header = markdown.split("---")[1]
    return re.findall(r"^\s+- (.+)$", header, re.MULTILINE)


def read_title(markdown):
    """The title line looks like: # [217. Contains Duplicate](https://leetcode.com/problems/contains-duplicate)"""
    match = re.search(r"^# \[(\d+)\. (.+?)\]\((.+?)\)", markdown, re.MULTILINE)
    number = int(match.group(1))
    title = match.group(2)
    url = match.group(3)
    return number, title, url


def html_to_text(description_html):
    """Remove HTML tags but keep paragraphs and exponents readable."""
    soup = BeautifulSoup(description_html, "html.parser")
    for tag in soup.find_all("sup"):
        tag.replace_with("^" + tag.get_text())

    for tag in soup.find_all(["p", "li", "pre", "div", "br"]):
        tag.insert_after("\n")

    text = html.unescape(soup.get_text(""))

    text = re.sub(r"[ \t\xa0]+", " ", text) 
    text = re.sub(r" *\n *", "\n", text)
    text = re.sub(r"\n{3,}", "\n\n", text)
    return text.strip()


def read_description(markdown):
    """Return (statement, constraints, full_text) for one problem."""
    start = markdown.split("<!-- description:start -->")[1]
    description_html = start.split("<!-- description:end -->")[0]
    full_text = html_to_text(description_html)
    statement = re.split(r"\n\s*Example\s*1\s*:", full_text)[0].strip()
    match = re.search(r"\n\s*Constraints\s*:\s*\n(.*?)(\n\s*Follow[- ]?up|$)", full_text, re.DOTALL)
    constraints = match.group(1).strip() if match else ""

    return statement, constraints, full_text

def build_row(problem, markdown):
    """Combine NeetCode's info with the parsed problem text."""
    number, title, url = read_title(markdown)
    statement, constraints, full_text = read_description(markdown)
    return {
        "id": number,
        "title": title,
        "slug": url.rstrip("/").split("/")[-1],
        "url": url,
        "pattern": problem["pattern"],
        "difficulty": problem["difficulty"],
        "neetcode150": bool(problem.get("neetcode150")),
        "blind75": bool(problem.get("blind75")),
        "leetcode_tags": read_tags(markdown),
        "statement": statement,
        "constraints": constraints,
        "full_text": full_text,
    }


def save_jsonl(rows, path):
    with open(path, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")


def save_csv(rows, path):
    with open(path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0]))
        writer.writeheader()
        for row in rows:
            csv_row = dict(row)
            csv_row["leetcode_tags"] = "|".join(row["leetcode_tags"])
            writer.writerow(csv_row)


site_file = "raw/neetcode.json"
md_dir = "raw/md"
out_dir = "data"
os.makedirs(out_dir, exist_ok=True)

with open(site_file, encoding="utf-8") as f:
    problems = json.load(f)

rows = []
for problem in problems:
    if problem["pattern"] in SKIP_PATTERNS:
        continue
    with open(os.path.join(md_dir, problem["code"] + ".md"), encoding="utf-8") as f:
        markdown = f.read()
    rows.append(build_row(problem, markdown))

rows.sort(key=lambda row: row["id"])
save_jsonl(rows, os.path.join(out_dir, "problems.jsonl"))
save_csv(rows, os.path.join(out_dir, "problems.csv"))

print(f"Saved {len(rows)} problems ({sum(r['neetcode150'] for r in rows)} from the NeetCode 150)")

#extra immediate validation
short = [r["id"] for r in rows if len(r["statement"]) < 40]
if short:
    print("Warning - suspiciously short statements:", short)
if len({r["id"] for r in rows}) != len(rows):
    print("Warning - duplicate problem IDs")
