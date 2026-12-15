# Task 2: get students' test scores from an API, work out the average, and draw a bar chart.
#
# There is no public API for student scores, so I made my own data (scores.json)
# and serve it with Python's built-in web server. The script fetches it over HTTP,
# the same way it would fetch from any other API.
#
# Run from the repo root, in two terminals:
#     terminal 1:  python -m http.server 8000 --bind 127.0.0.1 --directory task2_scores_chart
#     terminal 2:  python task2_scores_chart/scores_chart.py
#
# --bind 127.0.0.1: only this computer can reach the server (by default it's open to the network)
# --directory: only this folder is served, not the whole repo
from pathlib import Path

import matplotlib.pyplot as plt
import requests

API_URL = "http://127.0.0.1:8000/scores.json"
CHART_FILE = Path(__file__).parent / "scores_chart.png"    # next to this script
SERVER_COMMAND = "python -m http.server 8000 --bind 127.0.0.1 --directory task2_scores_chart"


def fetch_scores():
    try:
        response = requests.get(API_URL, timeout=10)
        response.raise_for_status()
    except requests.exceptions.ConnectionError:
        print("Server not running. Start it from the repo root with:")
        print("   ", SERVER_COMMAND)
        raise SystemExit(1)
    except requests.exceptions.HTTPError as error:
        print("API request failed:", error)
        print("If it's a 404, the server is probably serving the wrong folder. Start it with:")
        print("   ", SERVER_COMMAND)
        raise SystemExit(1)
    except requests.exceptions.RequestException as error:
        print("API request failed:", error)
        raise SystemExit(1)
    return response.json()


def clean_scores(records):
    # Keep only scores that are a number from 0 to 100. Print why the others were skipped.
    names, scores = [], []
    for record in records:
        name = record.get("name")
        score = record.get("score")

        if score is None:
            print(f"  skipped {name}: no score")
            continue
        came_as_text = isinstance(score, str)
        if came_as_text:
            try:
                score = float(score)    # a number sent as text, like "88"
            except ValueError:
                print(f"  skipped {name}: score is not a number ({score!r})")
                continue
        # float("nan") works in Python, but nan fails this check, so it is skipped here too
        if not 0 <= score <= 100:
            print(f"  skipped {name}: score {score} is not between 0 and 100")
            continue
        if came_as_text:
            print(f"  note {name}: score came as text, used it as {score:g}")

        names.append(name)
        scores.append(score)
    return names, scores


def draw_chart(names, scores, average):
    plt.figure(figsize=(10, 5))
    plt.bar(names, scores, color="steelblue")
    plt.axhline(average, color="red", linestyle="--", label=f"Average = {average:.2f}")
    plt.title("Student test scores")
    plt.xlabel("Student")
    plt.ylabel("Score (out of 100)")
    plt.ylim(0, 100)    # fixed scale, so small differences don't look bigger than they are
    plt.legend(loc="upper right")
    plt.tight_layout()
    plt.savefig(CHART_FILE, dpi=120)


def main():
    records = fetch_scores()
    print(f"Got {len(records)} records from the API")
    names, scores = clean_scores(records)

    if not scores:    # avoid dividing by zero
        print("No valid scores, nothing to average.")
        return

    average = sum(scores) / len(scores)
    best = scores.index(max(scores))
    worst = scores.index(min(scores))
    print(f"\nValid scores: {len(scores)}")
    print(f"Average score: {average:.2f}")
    print(f"Highest: {names[best]} ({scores[best]:g})   Lowest: {names[worst]} ({scores[worst]:g})")

    draw_chart(names, scores, average)
    print(f"Chart saved as {CHART_FILE.parent.name}/{CHART_FILE.name}")


if __name__ == "__main__":
    main()
