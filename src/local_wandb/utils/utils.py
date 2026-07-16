import pandas as pd

def dict_to_df(metadata: dict, config: dict, summary: dict):
    metadata_df = pd.DataFrame({f"metadata.{k}": [v] for k, v in metadata.items()})
    config_df = pd.DataFrame({f"config.{k}": [v] for k, v in config.items()})
    summary_df = pd.DataFrame({f"summary.{k}": [v] for k, v in summary.items()})
    df = pd.concat([metadata_df, config_df, summary_df], axis=1)
    return df