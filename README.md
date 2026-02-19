# IDX Quant Agent Workflow

This repository packages the three-agent system for Indonesian (IDX) quality-focused quant research:

1. **Orchestrator** – gpt-5.3-codex
2. **Researcher** – gpt-5.2 reasoning
3. **Screener** – gpt-5.2

It includes directory scaffolding, prompt templates, automation scripts, and data/log folders to bootstrap the workflow described in `../quant-agent-workflow.md`.

## Layout

```
idx-quant-agents/
├── README.md
├── config
│   ├── agents.yaml
│   └── schedule.yaml
├── data
│   └── idx
│       ├── latest.parquet
│       └── universe.csv
├── logs
│   └── agents
│       ├── orchestrator.jsonl
│       ├── researcher.jsonl
│       └── screener.jsonl
├── scripts
│   ├── fetch_idx_data.py
│   ├── run_agent.py
│   └── scheduler.py
└── agents
    ├── orchestrator.py
    ├── researcher.py
    └── screener.py
```

(Generated files such as `latest.parquet`/logs will appear after you run the scripts.)

## Quick Start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
python scripts/fetch_idx_data.py --universe data/idx/universe.csv
python scripts/run_agent.py orchestrator --state state/orchestrator_state.json
```

See `config/agents.yaml` for model assignments and prompt templates, and `scripts/scheduler.py` for cron-friendly entry points.
