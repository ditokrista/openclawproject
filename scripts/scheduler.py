#!/usr/bin/env python3
"""Lightweight wrapper to mirror schedule.yaml jobs via cron or OpenClaw cron."""

from __future__ import annotations

import argparse
import pathlib
import subprocess
import sys

import yaml


def run_job(script: str) -> int:
    print(f"[scheduler] running: {script}")
    return subprocess.call(script, shell=True)


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--config", default="config/schedule.yaml")
    parser.add_argument("--job", help="Optional job name to run once")
    args = parser.parse_args()

    cfg = yaml.safe_load(pathlib.Path(args.config).read_text())
    jobs = cfg.get("jobs", [])

    if args.job:
        job = next((j for j in jobs if j["name"] == args.job), None)
        if not job:
            sys.exit(f"Job {args.job} not found")
        sys.exit(run_job(job["script"]))

    for job in jobs:
        print(f"{job['name']} -> {job['cron']} : {job['script']}")


if __name__ == "__main__":
    main()
