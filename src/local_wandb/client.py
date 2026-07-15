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
