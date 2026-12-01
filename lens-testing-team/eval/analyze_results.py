import csv
import json
from pathlib import Path
from statistics import mean

HERE = Path(__file__).parent


def read_csv(path):
    with path.open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def write_csv(path, rows):
    with path.open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=list(rows[0]),
        )
        writer.writeheader()
        writer.writerows(rows)


def main():
    results = read_csv(HERE / "results.csv")
    scores = read_csv(HERE / "blind" / "scores.csv")

    mapping = json.loads((HERE / "blind-key.json").read_text(encoding="utf-8"))

    assert len(results) == 10
    assert len(scores) == 10
    assert len(mapping) == 10

    assert {row["sample"] for row in scores} == set(mapping)

    score_index = {}

    for row in scores:
        sample = row["sample"]
        source = mapping[sample]
        quality = int(row["quality"])

        assert quality in (0, 1, 2)

        key = (source["id"], source["system"])

        assert key not in score_index

        score_index[key] = {
            "sample": sample,
            "quality": quality,
            "comment": row["comment"],
        }

    combined = []

    for row in results:
        key = (row["id"], row["system"])
        combined.append(
            {
                **row,
                **score_index[key],
            }
        )

    write_csv(HERE / "evaluated-results.csv", combined)

    print("========== UNBLINDED RESULTS ==========")
    print(f"{'Sample':8} {'Request':8} {'System':8} {'Quality':8}")

    for row in sorted(combined, key=lambda x: x["sample"]):
        print(f"{row['sample']:8} {row['id']:8} {row['system']:8} {row['quality']:8}")

    summary = {}

    for system in ("team", "solo"):
        rows = [row for row in combined if row["system"] == system]

        assert len(rows) == 5

        summary[system] = {
            "runs": len(rows),
            "total_test_cases": sum(int(row["test_cases"]) for row in rows),
            "average_test_cases": mean(int(row["test_cases"]) for row in rows),
            "format_issues": sum(int(row["format_issues"]) for row in rows),
            "average_drafts": mean(int(row["drafts"]) for row in rows),
            "total_llm_calls": sum(int(row["llm_calls"]) for row in rows),
            "average_llm_calls": mean(int(row["llm_calls"]) for row in rows),
            "total_tokens": sum(int(row["tokens"]) for row in rows),
            "average_tokens": mean(int(row["tokens"]) for row in rows),
            "total_seconds": round(sum(float(row["seconds"]) for row in rows), 3),
            "average_seconds": round(mean(float(row["seconds"]) for row in rows), 3),
            "total_quality": sum(int(row["quality"]) for row in rows),
            "average_quality": mean(int(row["quality"]) for row in rows),
            "maximum_quality": len(rows) * 2,
            "quality_percent": mean(int(row["quality"]) for row in rows) * 50,
        }

    print("\n========== SYSTEM COMPARISON ==========")
    print(f"{'Metric':28} {'Team':>12} {'Solo':>12}")

    for key in summary["team"]:
        team = summary["team"][key]
        solo = summary["solo"][key]

        print(f"{key:28} {team:12.3f} {solo:12.3f}")

    team = summary["team"]
    solo = summary["solo"]

    comparison = {
        "llm_calls_ratio": round(team["total_llm_calls"] / solo["total_llm_calls"], 3),
        "tokens_ratio": round(team["total_tokens"] / solo["total_tokens"], 3),
        "time_ratio": round(team["total_seconds"] / solo["total_seconds"], 3),
        "quality_difference": round(
            team["average_quality"] - solo["average_quality"], 3
        ),
    }

    print("\n========== RELATIVE DIFFERENCES ==========")

    for key, value in comparison.items():
        print(f"{key}: {value}")

    print("\n========== PAIRED QUALITY ==========")

    wins = {"team": 0, "solo": 0, "tie": 0}

    for request_id in sorted({row["id"] for row in combined}):
        pair = {
            row["system"]: int(row["quality"])
            for row in combined
            if row["id"] == request_id
        }

        if pair["team"] > pair["solo"]:
            winner = "team"
        elif pair["solo"] > pair["team"]:
            winner = "solo"
        else:
            winner = "tie"

        wins[winner] += 1

        print(
            f"{request_id}: Team={pair['team']}, Solo={pair['solo']}, Result={winner}"
        )

    print("Team wins:", wins["team"])
    print("Solo wins:", wins["solo"])
    print("Ties:", wins["tie"])

    (HERE / "summary.json").write_text(
        json.dumps(
            {
                "systems": summary,
                "comparison": comparison,
                "paired_quality": wins,
            },
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    write_csv(
        HERE / "summary.csv",
        [{"system": system, **metrics} for system, metrics in summary.items()],
    )

    print("\n========== SAVED FILES ==========")
    print("eval/evaluated-results.csv")
    print("eval/summary.csv")
    print("eval/summary.json")
    print("API calls: 0")
    print("Status: OK")


if __name__ == "__main__":
    main()
