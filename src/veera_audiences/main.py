"""python -m veera_audiences.main [data_dir] [--csv portfolio.csv]"""
import argparse
import json

from .data_loader import load_dataset
from .optimizer import PortfolioOptimizer
from .report import build_report, timed_select, write_portfolio_csv


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("data", nargs="?", default="data")
    ap.add_argument("--csv")
    a = ap.parse_args()
    ds = load_dataset(a.data)
    sel, ms = timed_select(PortfolioOptimizer(), ds)
    print(json.dumps(build_report(ds, sel, ms, dataset_id=a.data), indent=2))
    if a.csv:
        write_portfolio_csv(a.csv, ds, sel)


if __name__ == "__main__":
    main()
