from __future__ import annotations

import json
import pathlib
from dataclasses import dataclass, field
from typing import Any

from rich.console import Console

console = Console()


@dataclass
class AgentBase:
    config: dict[str, Any]
    name: str = field(init=False)

    def __post_init__(self) -> None:
        self.name = self.__class__.__name__.replace("Agent", "").lower()
        log_path = pathlib.Path(self.config.get("log_path", f"logs/agents/{self.name}.jsonl"))
        log_path.parent.mkdir(parents=True, exist_ok=True)
        self.log_path = log_path

    def log(self, payload: dict[str, Any]) -> None:
        with self.log_path.open("a") as fh:
            fh.write(json.dumps(payload) + "\n")

    def call_model(self, *, model: str, system_prompt: str, user_content: str, reasoning: bool = False) -> str:
        from openai import OpenAI  # local import to avoid hard dep unless used

        client = OpenAI()
        kwargs: dict[str, Any] = {
            "model": model,
            "input": [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_content},
            ],
        }
        if reasoning:
            kwargs["reasoning"] = {"effort": "medium"}
        response = client.responses.create(**kwargs)
        return response.output_text

    def run(self, payload: dict[str, Any], state_path: pathlib.Path | None = None) -> dict[str, Any]:
        raise NotImplementedError
