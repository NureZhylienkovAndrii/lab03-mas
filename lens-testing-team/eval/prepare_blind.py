import csv
import json
import random
from pathlib import Path

HERE = Path(__file__).parent
OUTPUT = HERE / "outputs"
BLIND = HERE / "blind"


def render_sample(sample_id, request, suite):
    lines = [
        f"# Зразок {sample_id}",
        "",
        "## Початковий запит",
        "",
        request,
        "",
        "## Тест-кейси",
        "",
    ]

    for case in suite.get("test_cases", []):
        lines.extend(
            [
                f"### {case['id']} — {case['title']}",
                "",
                f"Початкові умови: {case['preconditions']}",
                "",
                f"Вхідні дані: {case['input_data']}",
                "",
                "Кроки виконання:",
                "",
            ]
        )

        for index, step in enumerate(case["steps"], 1):
            lines.append(f"{index}. {step}")

        lines.extend(
            [
                "",
                f"Очікуваний результат: {case['expected_result']}",
                "",
                f"Пріоритет: {case['priority']}",
                "",
            ]
        )

    lines.extend(
        [
            "## Припущення та непідтверджені вимоги",
            "",
        ]
    )

    assumptions = suite.get("assumptions", [])

    if assumptions:
        lines.extend(f"- {item}" for item in assumptions)
    else:
        lines.append("Не зазначено.")

    return "\n".join(lines) + "\n"


def main():
    BLIND.mkdir(exist_ok=True)

    key_path = HERE / "blind-key.json"

    if key_path.exists():
        raise RuntimeError("Blind evaluation already prepared")

    paths = sorted(OUTPUT.glob("*.json"))

    assert len(paths) == 10

    random.SystemRandom().shuffle(paths)

    mapping = {}
    rows = []
    combined = []

    for index, path in enumerate(paths, 1):
        sample_id = f"B{index:02d}"

        result = json.loads(path.read_text(encoding="utf-8"))

        system = result["system"]
        state = result["state"]

        if system == "solo":
            state = state["solo"]

        report = render_sample(
            sample_id,
            result["request"],
            state["test_suite"],
        )

        (BLIND / f"{sample_id}.md").write_text(
            report,
            encoding="utf-8",
        )

        combined.append(report)

        mapping[sample_id] = {
            "id": result["id"],
            "system": system,
            "source": path.name,
        }

        rows.append(
            {
                "sample": sample_id,
                "quality": "",
                "comment": "",
            }
        )

    key_path.write_text(
        json.dumps(mapping, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    with (BLIND / "scores.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=["sample", "quality", "comment"],
        )
        writer.writeheader()
        writer.writerows(rows)

    (BLIND / "all-samples.md").write_text(
        "\n\n---\n\n".join(combined),
        encoding="utf-8",
    )

    print("========== BLIND EVALUATION ==========")
    print(f"Anonymous samples: {len(mapping)}")
    print("Sample identifiers: B01-B10")
    print("Architecture labels: removed")
    print("Execution metrics: removed")
    print("Reviewer decisions: removed")
    print("Evaluation sheet: eval/blind/scores.csv")
    print("Combined samples: eval/blind/all-samples.md")
    print("Mapping: saved separately")
    print("API calls: 0")
    print("Status: OK")


if __name__ == "__main__":
    main()
