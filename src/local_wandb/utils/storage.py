from pathlib import Path
import json
from abc import ABC, abstractmethod
import pandas as pd


class BaseCache(ABC):
    """Abstract base class for cache implementations."""
    def __init__(self, root: Path):
        self.root = root
        self.root.mkdir(parents=True, exist_ok=True)

    @abstractmethod
    def write(self, path: Path, data) -> None:
        """Write data to a file."""
        ...

    @abstractmethod
    def _read(self, path: Path):
        """Read data from a file."""
        ...

    def read(self, path: Path):
        if not path.exists():
            return None
        return self._read(path)

    @property
    @abstractmethod
    def _metadata_path(self) -> Path:
        ...

    @property
    @abstractmethod
    def _history_path(self) -> Path:
        ...

    @abstractmethod
    def write_metadata(self, metadata: dict, config: dict, summary: dict) -> None:
        ...

    @abstractmethod
    def write_history(self, history: list[dict]) -> None:
        ...

    @property
    @abstractmethod
    def metadata(self) -> dict:
        ...

    @property
    @abstractmethod
    def config(self) -> dict:
        ...

    @property
    @abstractmethod
    def summary(self) -> dict:
        ...

    @property
    @abstractmethod
    def history(self) -> list[dict]:
        ...


class JsonCache(BaseCache):
    """Cache implementation that stores data as JSON files."""

    def write(self, path: Path, data) -> None:
        with open(path, "w") as f:
            json.dump(data, f, indent=2, default=str)

    def _read(self, path: Path) -> dict | list:
        with open(path, "r") as f:
            return json.load(f)

    @property
    def _metadata_path(self) -> Path:
        return self.root / "metadata.json"

    @property
    def _history_path(self) -> Path:
        return self.root / "history.json"

    def write_metadata(self, metadata: dict, config: dict, summary: dict) -> None:
        combined = {
            "metadata": metadata,
            "config": config,
            "summary": summary,
        }
        self.write(self._metadata_path, combined)

    def write_history(self, history: list[dict]) -> None:
        self.write(self._history_path, history)

    @property
    def metadata(self) -> dict:
        data = self.read(self._metadata_path)
        return data.get("metadata", {}) if data else None

    @property
    def config(self) -> dict:
        data = self.read(self._metadata_path)
        return data.get("config", {}) if data else None

    @property
    def summary(self) -> dict:
        data = self.read(self._metadata_path)
        return data.get("summary", {}) if data else None

    @property
    def history(self) -> list[dict]:
        return self.read(self._history_path)


class CSVCache(BaseCache):
    """Cache implementation that stores data as CSV files using pandas DataFrames."""

    def write(self, path: Path, data) -> None:
        if isinstance(data, list):
            df = pd.DataFrame(data)
            df.to_csv(path, index=False)
        elif isinstance(data, pd.DataFrame):
            data.to_csv(path, index=False)

    def _read(self, path: Path) -> pd.DataFrame:
        return pd.read_csv(path)

    @property
    def _metadata_path(self) -> Path:
        return self.root / "metadata.csv"

    @property
    def _history_path(self) -> Path:
        return self.root / "history.csv"

    def write_metadata(self, metadata: dict, config: dict, summary: dict) -> None:
        # Store nested dicts as JSON strings in the CSV

        metadata_df = pd.DataFrame({f"metadata.{k}": [v] for k, v in metadata.items()})
        config_df = pd.DataFrame({f"config.{k}": [v] for k, v in config.items()})
        summary_df = pd.DataFrame({f"summary.{k}": [v] for k, v in summary.items()})
        df = pd.concat([metadata_df, config_df, summary_df], axis=1)
        self.write(self._metadata_path, df)

    def write_history(self, history: list[dict]) -> None:
        df = pd.DataFrame(history)
        self.write(self._history_path, df)

    @property
    def metadata(self) -> dict:
        df = self.read(self._metadata_path)
        if df is None or df.empty:
            return
        metadata_columns = [col for col in df.columns if col.startswith("metadata.")]
        result = df.iloc[0][metadata_columns].to_dict()
        result = {k[len("metadata."):]: v for k, v in result.items()}
        return result

    @property
    def config(self) -> dict:
        df = self.read(self._metadata_path)
        if df is None or df.empty:
            return
        config_columns = [col for col in df.columns if col.startswith("config.")]
        result = df.iloc[0][config_columns].to_dict()
        result = {k[len("config."):]: v for k, v in result.items()}
        return result

    @property
    def summary(self) -> dict:
        df = self.read(self._metadata_path)
        if df is None or df.empty:
            return
        summary_columns = [col for col in df.columns if col.startswith("summary.")]
        result = df.iloc[0][summary_columns].to_dict()
        result = {k[len("summary."):]: v for k, v in result.items()}
        return result

    @property
    def history(self) -> list[dict]:
        df = self.read(self._history_path)
        return df.to_dict(orient="records") if df is not None else None
