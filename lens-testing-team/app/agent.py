import os

from dotenv import load_dotenv
from google.adk import Workflow
from google.adk.apps import App
from google.adk.models import Gemini
from google.adk.models.base_llm import BaseLlm
from google.adk.workflow import JoinNode
from google.genai import types

from .agents import build_agents
from .nodes import format_check, gate, intake, publish, reject

load_dotenv()

MODEL = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")


def build_workflow(model: BaseLlm | str) -> Workflow:
    agents = build_agents(model)
    reviews = JoinNode(name="reviews")

    return Workflow(
        name="lens_testing_team",
        max_concurrency=2,
        edges=[
            ("START", intake),
            (
                intake,
                {
                    "ok": agents["designer"],
                    "reject": reject,
                },
            ),
            (agents["designer"], format_check),
            (
                format_check,
                {
                    "ok": (
                        agents["edge_reviewer"],
                        agents["requirements_reviewer"],
                    ),
                    "fix": agents["designer"],
                    "publish": publish,
                },
            ),
            (agents["edge_reviewer"], reviews),
            (agents["requirements_reviewer"], reviews),
            (reviews, gate),
            (
                gate,
                {
                    "revise": agents["designer"],
                    "publish": publish,
                },
            ),
        ],
    )


root_agent = build_workflow(
    Gemini(
        model=MODEL,
        retry_options=types.HttpRetryOptions(attempts=3),
    )
)

app = App(
    root_agent=root_agent,
    name="app",
)
