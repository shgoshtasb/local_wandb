from datetime import datetime
from pathlib import Path
import pandas as pd
from tqdm import tqdm
from typing import Any

from local_wandb.base import WandbBase
from local_wandb.client import WandbClient
from local_wandb.run import WandbRun
from local_wandb.utils.utils import dictlist_to_df


class WandbProject(WandbBase):
    def __init__(self, project_name, entity, main_dir, cache_format="json", **filters):
        super().__init__(project_name, main_dir)
        self.entity = entity
        self.default_filters = filters
        self._client = WandbClient(project_name, entity)
        self._runs: list[WandbRun] | None = None
        self.last_crawled = None
        self.cache_format = cache_format

    @property
    def runs(self) -> list[WandbRun]:
        if self._runs is None:
            self.get_runs()
        return self._runs

    def get_runs(self, **filters) -> list[WandbRun]:
        """Fetch runs with merged filters and cache each one locally."""
        merged = {**self.default_filters, **filters}
        api_runs = self._client.get_run_list(**merged)
        self._runs = [
            WandbRun(api_run, self.project_name, self.main_dir, self.cache_format)
            for api_run in api_runs
        ]
        self.last_crawled = datetime.now()
        return self.runs

    def get_dataframe(self, include_history: bool = False) -> tuple[pd.DataFrame, pd.DataFrame | None]:
        """Read run metadata and history from local disk and return as DataFrames.
            If history for a run doesn't exist on disk, it will be fetched using the API.

        Returns:
            A tuple of (metadata_df, history_df). history_df is None if include_history is False
            or no history data is available.
        """
        metadata_records = []
        history_records = []
        for run in tqdm(self.runs, desc="Collecting metadata"):
            meta = dictlist_to_df(metadata=run.metadata, config=run.config, summary=run.summary)
            # Add run_id and run_name to distinguish runs
            meta["run_id"] = run.id
            meta["run_name"] = run.name
            metadata_records.append(meta)

            if include_history:
                history = run.history
                if history is not None and len(history) > 0:
                    # Add run_id and run_name columns to each history row
                    history = pd.DataFrame(history)
                    history["metadata.id"] = run.id
                    history["metadata.name"] = run.name
                    history_records.append(history)

        metadata_df = pd.concat(metadata_records, axis=0)
        if history_records:
            history_df = pd.concat(history_records, axis=0)
        else:
            history_df = pd.DataFrame()

        return metadata_df, history_df

    def update_run(self, run_id, test_metrics: dict[str, Any]) -> None:
        run = self.get_run(run_id)
        assert run is not None, f"Couldn't find {run_id} in project {self.project_name}"
        summary = run.add_test_metrics(test_metrics)
        # Sync run metrics after update
        self._client.update_run_sumamry(run, test_metrics)

    def get_run(self, run_id):
        for run in self.runs:
            if run.id == run_id:
                return run
        return None