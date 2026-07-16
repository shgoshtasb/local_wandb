import pandas as pd

def dictlist_to_df(**kwargs):
    combined = _flatten_dict(kwargs)
    df = pd.DataFrame({k: [v] for k, v in combined.items()})
    return df

def _flatten_dict(d: dict, parent_key: str = "", sep: str = ".") -> dict:
    """Flatten a nested dictionary using dot notation for keys."""
    items = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else k
        if isinstance(v, dict):
            items.extend(_flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, v))
    return dict(items)
