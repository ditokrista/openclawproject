from __future__ import annotations

import json
import pathlib
from typing import Any

from .base import AgentBase


class ResearcherAgent(AgentBase):
    def run(self, payload: dict[str, Any], state_path: pathlib.Path | None = None) -> dict[str, Any]:
        system_prompt = self.config["system_prompt"]
        user_content = json.dumps(payload, indent=2)
        text = self.call_model(
            model=self.config["model"],
            system_prompt=system_prompt,
            user_content=user_content,
            reasoning=self.config.get("reasoning", False),
        )
        result = {
            "agent": "researcher",
            "timestamp": payload["timestamp"],
            "input": payload,
            "output": text,
        }
        if state_path:
            state_path.parent.mkdir(parents=True, exist_ok=True)
            state_path.write_text(text)
        self.log(result)
        return result
