import asyncio
import csv
import json
from pathlib import Path

from google.adk.models import Gemini
from google.genai import types

from app.agent import MODEL, build_workflow
from app.baseline import build_solo_agent
from app.nodes import format_issues
from run_cli import run_once

HERE = Path(__file__).parent
OUTPUT = HERE / "outputs"
PAUSE = 30


def normalize_state(result: dict, system: str) -> dict:
    state = result["state"]

    if system == "solo":
        state = dict(state.get("solo") or {})
        state["drafts"] = 1
        state["stop_reason"] = "single_call"

    return state


def metrics(state: dict, result: dict) -> dict:
    suite = state.get("test_suite") or {}
    edge = state.get("edge_review") or {}
    requirements = state.get("requirements_review") or {}

    return {
        "test_cases": len(suite.get("test_cases", [])),
        "format_issues": len(format_issues(suite)),
        "assumptions": len(suite.get("assumptions", [])),
        "edge_approved": edge.get("approved"),
        "requirements_approved": requirements.get("approved"),
        "drafts": state.get("drafts", 1),
        "stop_reason": state.get("stop_reason"),
        "llm_calls": sum(result["llm_calls"].values()),
        "tokens": sum(result["tokens"].values()),
        "seconds": result["seconds"],
    }


def save_csv(rows: list[dict]) -> None:
    if not rows:
        return

    with (HERE / "results.csv").open("w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)


async def experiment() -> None:
    OUTPUT.mkdir(exist_ok=True)

    requests = json.loads((HERE / "requests.json").read_text(encoding="utf-8"))

    model = Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    )

    rows = []

    for item in requests:
        request_id = item["id"]
        request = item["request"]

        for system in ("team", "solo"):
            path = OUTPUT / f"{request_id}-{system}.json"

            if path.exists():
                result = json.loads(path.read_text(encoding="utf-8"))

                if (
                    result.get("model") != MODEL
                    or result.get("request") != request
                    or result.get("system") != system
                ):
                    raise RuntimeError(f"Incompatible saved result: {path}")

                print(
                    f"[{request_id} / {system}] Cached result",
                    flush=True,
                )
            else:
                print(
                    f"[{request_id} / {system}] Running...",
                    flush=True,
                )

                agent = (
                    build_workflow(model)
                    if system == "team"
                    else build_solo_agent(model)
                )

                result = await run_once(agent, request)

                state = normalize_state(result, system)

                if not state.get("test_suite"):
                    raise RuntimeError(f"No test suite: {request_id}/{system}")

                result["id"] = request_id
                result["system"] = system
                result["request"] = request
                result["model"] = MODEL

                path.write_text(
                    json.dumps(
                        result,
                        ensure_ascii=False,
                        indent=2,
                    ),
                    encoding="utf-8",
                )

                await asyncio.sleep(PAUSE)

            state = normalize_state(result, system)

            row = {
                "id": request_id,
                "system": system,
                **metrics(state, result),
            }

            rows.append(row)
            save_csv(rows)

            print(
                f"  Cases: {row['test_cases']} | "
                f"Format issues: {row['format_issues']} | "
                f"Calls: {row['llm_calls']} | "
                f"Tokens: {row['tokens']} | "
                f"Time: {row['seconds']} s | "
                f"Stop: {row['stop_reason']}",
                flush=True,
            )

    print("\n========== EXPERIMENT COMPLETE ==========")
    print(f"Model: {MODEL}")
    print(f"Requests: {len(requests)}")
    print(f"Completed runs: {len(rows)}")
    print(f"Results: {HERE / 'results.csv'}")
    print(f"Outputs: {OUTPUT}")


if __name__ == "__main__":
    asyncio.run(experiment())
