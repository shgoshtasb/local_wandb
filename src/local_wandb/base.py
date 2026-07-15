from pathlib import Path

class WandbBase:
    def __init__(self, project_name, main_dir):
        self.main_dir = main_dir
        self.project_name = project_name
        self.project_path = Path(self.main_dir) / self.project_name

        self.setup()

    def setup(self):
        self.project_path.mkdir(parents=True, exist_ok=True)
    
