#!/usr/bin/env python3
"""CLI entry point for Orchestrator, Researcher, and Screener agents."""

from __future__ import annotations

import argparse
import json
import pathlib
import sys
from typing import Any

import pendulum
import yaml

from agents import orchestrator, researcher, screener

AGENT_MODULES = {
    "orchestrator": orchestrator.OrchestratorAgent,
    "researcher": researcher.ResearcherAgent,
    "screener": screener.ScreenerAgent,
}


def load_config(path: pathlib.Path) -> dict[str, Any]:
    with path.open() as fh:
        return yaml.safe_load(fh)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("agent", choices=AGENT_MODULES.keys())
    parser.add_argument("--config", default="config/agents.yaml")
    parser.add_argument("--state", type=pathlib.Path, help="Optional path to persist agent state")
    parser.add_argument("--task", help="Explicit task name (orchestrator)")
    parser.add_argument("--input", type=pathlib.Path, help="Input JSON payload")
    args = parser.parse_args()

    cfg = load_config(pathlib.Path(args.config))
    agent_cls = AGENT_MODULES[args.agent]
    agent = agent_cls(cfg[args.agent])

    payload: dict[str, Any] = {}
    if args.input:
        payload = json.loads(args.input.read_text())
    payload.setdefault("timestamp", pendulum.now("UTC").isoformat())
    if args.task:
        payload["task"] = args.task

    result = agent.run(payload, state_path=args.state)
    json.dump(result, sys.stdout, indent=2)
    sys.stdout.write("\n")


if __name__ == "__main__":
    main()
