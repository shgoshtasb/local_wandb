from datetime import datetime

from local_wandb.base import WandbBase
from local_wandb.client import WandbClient
from local_wandb.run import WandbRun


class WandbProject(WandbBase):
    def __init__(self, project_name, entity, main_dir, **filters):
        super().__init__(main_dir, project_name)
        self.entity = entity
        self.default_filters = filters
        self._client = WandbClient(project_name, entity)
        self._runs: list[WandbRun] | None = None
        self.last_crawled = None

    @property
    def runs(self) -> list[WandbRun]:
        """Fetch runs from W&B and persist each one locally."""
        if self._runs is None:
            api_runs = self._client.get_run_list(**self.default_filters)
            self._runs = [
                WandbRun(api_run, self.main_dir, self.project_name)
                for api_run in api_runs
            ]
            self.last_crawled = datetime.now()
        return self._runs

    def get_runs(self, **filters) -> list[WandbRun]:
        """Fetch runs with merged filters and cache each one locally."""
        merged = {**self.default_filters, **filters}
        api_runs = self._client.get_run_list(**merged)
        self._runs = [
            WandbRun(api_run, self.main_dir, self.project_name)
            for api_run in api_runs
        ]
        self.last_crawled = datetime.now()
        return self.runs