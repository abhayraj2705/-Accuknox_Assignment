"""
Task 2: Fetch student test scores from an API, calculate the average,
and draw a bar chart.

Data source: students.json (a dataset I created), served over HTTP.
  - While developing: run a local server in a second terminal:
        cd task2_scores
        python -m http.server 8000
  - Final version: change SCORES_URL to the GitHub "raw" link of students.json.

Run from the AssignmentNo1 folder:
    python task2_scores/scores_chart.py
"""

import os

import matplotlib
matplotlib.use("Agg")  # draw straight to a file, no window needed
import matplotlib.pyplot as plt
import requests

SCORES_URL = "http://localhost:8000/students.json"
CHART_PATH = "output/scores_chart.png"


def fetch_scores(url):
    """Call the API and return the list of student records."""
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        return response.json()
    except requests.RequestException as error:
        print(f"Could not fetch scores from the API: {error}")
        return []


def keep_valid(records):
    """Keep only records with a numeric score between 0 and 100."""
    valid = []
    for record in records:
        name = record.get("name", "Unknown")
        score = record.get("score")

        if not isinstance(score, (int, float)):
            print(f"Skipped {name}: score is missing or not a number")
        elif score < 0 or score > 100:
            print(f"Skipped {name}: score {score} is outside 0-100")
        else:
            valid.append(record)
    return valid


def calculate_average(records):
    """Return the average score (0 if there are no records)."""
    if len(records) == 0:
        return 0
    scores = [record["score"] for record in records]
    return sum(scores) / len(scores)


def draw_chart(records, average):
    """Draw one bar per student plus a dashed average line, and save it as PNG."""
    names = [record["name"] for record in records]
    scores = [record["score"] for record in records]

    # green bar = at or above average, orange bar = below average
    colors = []
    for score in scores:
        if score >= average:
            colors.append("seagreen")
        else:
            colors.append("darkorange")

    plt.figure(figsize=(10, 6))
    plt.bar(names, scores, color=colors)
    plt.axhline(average, linestyle="--", color="red", label=f"Average: {average:.2f}")

    plt.title("Student Test Scores")
    plt.xlabel("Student")
    plt.ylabel("Score")
    plt.ylim(0, 100)
    plt.xticks(rotation=45)
    plt.legend()
    plt.tight_layout()
    plt.savefig(CHART_PATH, dpi=150)
    plt.close()


def main():
    os.makedirs("output", exist_ok=True)

    print(f"Fetching scores from {SCORES_URL} ...")
    records = fetch_scores(SCORES_URL)
    print(f"Received {len(records)} records")

    valid_records = keep_valid(records)
    if len(valid_records) == 0:
        print("No valid scores to show. Stopping.")
        return

    average = calculate_average(valid_records)
    scores = [record["score"] for record in valid_records]

    print()
    print(f"Students counted : {len(valid_records)}")
    print(f"Average score    : {average:.2f}")
    print(f"Highest score    : {max(scores)}")
    print(f"Lowest score     : {min(scores)}")

    draw_chart(valid_records, average)
    print(f"Chart saved to {CHART_PATH}")


if __name__ == "__main__":
    main()
