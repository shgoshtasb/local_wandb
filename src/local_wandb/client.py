import wandb
from tqdm import tqdm


class WandbClient:
    def __init__(self, project_name, entity):
        self.entity = entity
        self.project_name = project_name

        self.api = wandb.Api()

    def get_run_list(self, **filters):
        runs = self.api.runs(f"{self.entity}/{self.project_name}", filters=filters)
        return runs

    def update_run_sumamry(self, run, test_metrics: dict):
        try:
            api_run = self.api.run('/'.join(run.path))
            for k, v in test_metrics.items():
                api_run.summary[k] = v
            api_run.summary.update()
        except Exception as e:
            print(f"Warning: Failed to sync summary to server: {e}")