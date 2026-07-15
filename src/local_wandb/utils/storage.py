from pathlib import Path
import json

class JsonCache:
    @staticmethod
    def _write(path: Path, data) -> None:
        with open(path, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def _read(path: Path) -> dict | list:
        with open(path, "r") as f:
            return json.load(f)
