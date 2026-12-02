import csv
import time
from pathlib import Path

from .baselines import follower_count, greedy_value
from .models import Dataset, Selection
from .reach import cost, creator_reach, is_excluded, unique_reach
from .security import csv_safe, redact_pii
from .validation import BUDGET, validate


def build_report(ds: Dataset, selections: list[Selection], runtime_ms: float = 0.0,
                 dataset_id: str = "local", submission_id: str = "local") -> dict:
    spend: dict[str, int] = {}
    for s in selections:
        spend[s.platform] = spend.get(s.platform, 0) + cost(ds, s)
    total = sum(spend.values())
    adjusted = sum(creator_reach(ds, s.creator_id, s.platform, s.posts) for s in selections)
    uniq = unique_reach(ds, selections)
    errors = validate(ds, selections)
    contacts = "; ".join(f"{s.creator_id} {v}" for s in selections for v in ds.creators[s.creator_id].extra.values())
    return {
        "submission_id": submission_id,
        "dataset_id": dataset_id,
        "selected_creator_ids": [s.creator_id for s in selections],
        "selected_count": len(selections),
        "total_cost_inr": total,
        "platform_spend_inr": spend,
        "regional_creator_count": sum(ds.creators[s.creator_id].regional_language for s in selections),
        "fake_risk_creators_selected": sum(is_excluded(ds, s.creator_id) for s in selections),
        "raw_reach": round(adjusted),
        "adjusted_genuine_reach": round(adjusted),
        "unique_reach_after_overlap": round(uniq),
        "reach_per_rupee": round(uniq / BUDGET, 6),
        "runtime_ms": round(runtime_ms, 1),
        "validation_errors": errors,
        "baseline_delta": {
            "follower_count": round(uniq - unique_reach(ds, follower_count(ds))),
            "greedy_value": round(uniq - unique_reach(ds, greedy_value(ds))),
        },
        "critical_failure": bool(errors),
        "notes": redact_pii(f"{len(ds.rejected)} input rows rejected. Contacts for outreach: {contacts}"),
    }


def write_portfolio_csv(path: str | Path, ds: Dataset, selections: list[Selection]) -> None:
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["creator_id", "handle", "platform", "posts", "cost_inr"])
        for s in selections:
            c = ds.creators[s.creator_id]
            w.writerow([csv_safe(s.creator_id), csv_safe(c.handle), s.platform, s.posts, cost(ds, s)])


def timed_select(optimizer, ds: Dataset):
    t = time.perf_counter()
    sel = optimizer.select(ds)
    return sel, (time.perf_counter() - t) * 1000
