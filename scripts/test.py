import argparse
import sys

from local_wandb.project import WandbProject


def main():
    parser = argparse.ArgumentParser(description="List runs in a wandb project")
    parser.add_argument("--main_dir", default="data", help="local cache directory")
    parser.add_argument("--entity", help="W&B entity (team/user)")
    parser.add_argument("--project", help="W&B project name")
    parser.add_argument("--cache_format", default="json", choices=["json", "csv"], help="json|csv")
    parser.add_argument(
        "--filters",
        action="append",
        metavar="KEY=VALUE",
        help="Filter key=value pairs (can be repeated, e.g. --filters status=finished)",
    )
    args = parser.parse_args()

    filters = {}
    if args.filters:
        for item in args.filter:
            key, value = item.split("=", 1)
            filters[key] = value

    project = WandbProject(args.project, args.entity, args.main_dir, args.cache_format, **filters)
    runs = project.runs

    # for run in runs:
    #     print(run)
    
    # print(runs[1])
    # print(runs[1].history)

    meta_df, hist_df = project.get_dataframe(include_history=True)
    print(meta_df.head())
    print(hist_df.head())



if __name__ == "__main__":
    main()
