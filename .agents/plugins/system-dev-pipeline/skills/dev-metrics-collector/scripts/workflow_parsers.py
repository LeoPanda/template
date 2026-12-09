#!/usr/bin/env python3
"""Telemetry source abstraction (OTel-ready) and workflow_runs.jsonl parser."""
from abc import ABC, abstractmethod
from dataclasses import dataclass
import json
from pathlib import Path
from typing import Any, Dict, List


@dataclass
class WorkflowRunsSummary:
    runs_count: int = 0
    agent_runs: int = 0
    duration_sec: float = 0.0
    records: List[Dict[str, Any]] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.records is None:
            self.records = []


class TelemetrySource(ABC):
    """Abstract telemetry source interface for future OpenTelemetry (OTel) collector integration."""

    @abstractmethod
    def load_records(self, workspace_root: Path) -> List[Dict[str, Any]]:
        """Load raw telemetry records from the backing store."""


class WorkflowRunsParser(TelemetrySource):
    """Parses metrics/workflow_runs.jsonl emitted by Dynamic Workflows."""

    def load_records(self, workspace_root: Path) -> List[Dict[str, Any]]:
        runs_file = workspace_root / "metrics" / "workflow_runs.jsonl"
        if not runs_file.is_file():
            return []
        records: List[Dict[str, Any]] = []
        for line in runs_file.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s:
                continue
            try:
                rec = json.loads(s)
                if isinstance(rec, dict):
                    records.append(rec)
            except json.JSONDecodeError:
                continue
        return records

    def summarize(self, workspace_root: Path) -> WorkflowRunsSummary:
        records = self.load_records(workspace_root)
        agent_runs = sum(len(r.get("agents", [])) for r in records)
        duration_sec = round(sum(float(r.get("duration_sec", 0.0) or 0.0) for r in records), 3)
        return WorkflowRunsSummary(
            runs_count=len(records),
            agent_runs=agent_runs,
            duration_sec=duration_sec,
            records=records,
        )
