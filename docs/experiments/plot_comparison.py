import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np


root = Path(__file__).resolve().parents[2]

summary = json.loads(
    (root / "lens-testing-team/eval/summary.json")
    .read_text(encoding="utf-8")
)

team = summary["systems"]["team"]
solo = summary["systems"]["solo"]
comparison = summary["comparison"]

fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))

bars = axes[0].bar(
    ["Team", "Solo"],
    [team["average_quality"], solo["average_quality"]],
)

axes[0].bar_label(bars, fmt="%.1f")
axes[0].set_ylim(0, 2.2)
axes[0].set_ylabel("Оцінка якості, бали")
axes[0].set_title("Середня якість результатів")
axes[0].grid(axis="y", alpha=0.25)

metrics = ["Виклики LLM", "Токени", "Час"]
ratios = [
    comparison["llm_calls_ratio"],
    comparison["tokens_ratio"],
    comparison["time_ratio"],
]

x = np.arange(len(metrics))

bars = axes[1].bar(
    x - 0.18, ratios, 0.36, label="Team"
)

axes[1].bar(
    x + 0.18, [1, 1, 1], 0.36, label="Solo"
)

axes[1].bar_label(bars, fmt="%.2f")
axes[1].set_xticks(x, metrics)
axes[1].set_ylim(0, 9)
axes[1].set_ylabel("Відносна ресурсомісткість")
axes[1].set_title("Ціна мультиагентності")
axes[1].legend()
axes[1].grid(axis="y", alpha=0.25)

fig.tight_layout()

output = Path(__file__).parent / "figure-2-5.png"

fig.savefig(output, dpi=300, bbox_inches="tight")

print(output)
