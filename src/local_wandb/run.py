import json
from datetime import datetime
from pathlib import Path

import wandb

from local_wandb.base import WandbBase
from local_wandb.utils.storage import JsonCache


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
        self.run_path = Path(main_dir) / project_name / self._api_run.id
        self._metadata_file = self.run_path / "metadata.json"
        self._config_file = self.run_path / "config.json"
        self._summary_file = self.run_path / "summary.json"
        self._history_file = self.run_path / "history.json"
        self._artifacts_file = self.run_path / "artifacts.json"

        # Override it to also create the runs/ subdirectory and persist data.
        super().__init__(project_name, main_dir)

    def setup(self):
        super().setup()
        self.run_path.mkdir(parents=True, exist_ok=True)
        if self.cache_format == "json":
            self._cache = JsonCache
        else:
            raise NotImplemented
        self.cache()

    def cache(self, cache_history=False, cache_artifacts=False):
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
        self._cache._write(self._metadata_file, metadata)

        self._cache._write(self._config_file, self._api_run.config or {})
        self._cache._write(self._summary_file, self._api_run.summary or {})
        # Caching history and artifacts is disabled by default
        if cache_history:
            self._cache_history()
        if cache_artifacts:
            self._cache_artifacts()

    def _cache_history(self):
        history = self._fetch_history()
        self._cache._write(self._history_file, history)

    def _fetch_history(self) -> list[dict]:
        """Fetch run history as a list of dicts, one per step."""
        try:
            df = self._api_run.history(samples=float("inf"))
        except Exception:
            return []
        records = df.to_dict(orient="records")
        return records

    def _cache_artifacts(self):
        artifacts = self._fetch_artifacts()
        self._cache._write(self._artifacts_file, artifacts)

    def _fetch_artifacts(self) -> list[dict]:
        """Fetch artifact metadata for this run."""
        artifacts = []
        try:
            for artifact in self._api_run.artifacts():
                artifacts.append({
                    "id": artifact.id,
                    "name": artifact.name,
                    "type": artifact.type,
                    "aliases": list(artifact.aliases) if artifact.aliases else [],
                    "description": artifact.description or "",
                    "created_at": artifact.created_at.isoformat() if artifact.created_at else None,
                    "updated_at": artifact.updated_at.isoformat() if artifact.updated_at else None,
                })
        except Exception:
            pass
        return artifacts

    @property
    def metadata(self) -> dict:
        return self._cache._read(self._metadata_file)

    @property
    def config(self) -> dict:
        return self._cache._read(self._config_file)

    @property
    def summary(self) -> dict:
        return self._cache._read(self._summary_file)

    @property
    def history(self) -> list[dict]:
        if not self._history_file.exists():
            self._cache_history()
        return self._cache._read(self._history_file)

    @property
    def artifacts(self) -> list[dict]:
        if not self._artifacts_file.exists():
            self._cache_artifacts()
        return self._cache._read(self._artifacts_file)

    def __repr__(self) -> str:
        return (
            f"WandbRun(id={self.id!r}, name={self.name!r}, "
            f"state={self.state!r}, created={self.created_at})"
        )
