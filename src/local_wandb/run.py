import json
from datetime import datetime
from pathlib import Path
from typing import Any

import wandb

from local_wandb.base import WandbBase
from local_wandb.utils.storage import JsonCache, CSVCache


class WandbRun(WandbBase):
    """Local cache for W&B run full history and metadata in json format."""

    def __init__(self, run: wandb.apis.public.Run, project_name: str, main_dir: str, cache_format: str ="json"):
        self._api_run = run
        self.id = self._api_run.id
        self.name = self._api_run.name
        self.state = self._api_run.state
        self.created_at = self._api_run.created_at
        self.tags = list(self._api_run.tags) if self._api_run.tags else []
        self.notes = self._api_run.notes or ""
        self.group = self._api_run.group or ""
        self.job_type = self._api_run.job_type or ""
        self.sweep = self._api_run.sweep or ""
        self.entity = self._api_run.entity
        self.project = self._api_run.project
        self.path = self._api_run.path

        self.cache_format = cache_format

        # Run-specific directory: main_dir/project_name/{run_id}/
        self.root = Path(main_dir) / project_name / self._api_run.id

        # Override it to also create the runs/ subdirectory and persist data.
        super().__init__(project_name, main_dir)

    def setup(self):
        super().setup()
        if self.cache_format == "json":
            self._cache = JsonCache(self.root)
        elif self.cache_format == "csv":
            self._cache = CSVCache(self.root)
        else:
            raise NotImplemented
        self.cache()

    def cache(self, cache_history=False):
        """Write all run data to JSON files."""
        metadata = {
            "id": self.id,
            "name": self.name,
            "state": self.state,
            "created_at": self.created_at,
            "tags": self.tags,
            "notes": self.notes,
            "group": self.group,
            "job_type": self.job_type,
            "sweep": self.sweep,
            "entity": self.entity,
            "project": self.project,
            "path": self.path,
        }
        config = self._api_run.config or {}
        summary = dict(self._api_run.summary) or {}
        self._cache.write_metadata(metadata, config, summary)
        # Caching history is disabled by default
        if cache_history:
            self._cache_history()

    def _cache_history(self):
        history = self._fetch_history()
        self._cache.write_history(history)

    def _fetch_history(self) -> list[dict]:
        df = self._api_run.history()
        records = df.to_dict(orient="records")
        return records

    @property
    def metadata(self) -> dict:
        return self._cache.metadata

    @property
    def config(self) -> dict:
        return self._cache.config

    @property
    def summary(self) -> dict:
        return self._cache.summary

    @property
    def history(self) -> list[dict]:
        history = self._cache.history
        if history is None:
            self._cache_history()
            history = self._cache.history
        return history

    def add_test_metrics(self, test_metrics: dict[str, Any]) -> None:
        """Add test value metrics to the run, storing locally.
        """
        # Store locally
        self._api_run.summary.update(test_metrics)
        self.cache()
        return self._api_run.summary


    def __repr__(self) -> str:
        return (
            f"WandbRun(id={self.id!r}, name={self.name!r}, "
            f"state={self.state!r}, created={self.created_at})"
        )
