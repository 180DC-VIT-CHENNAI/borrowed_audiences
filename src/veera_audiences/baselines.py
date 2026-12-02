"""Comparison baselines. Both obey the hard rules so the comparison is fair."""
from .models import Dataset, Selection
from .reach import creator_reach, is_excluded
from .validation import BUDGET, MIN_REGIONAL, REQUIRED_CREATORS


def _fill(ds: Dataset, ranked: list[str]) -> list[Selection]:
    out, spend, regional = [], 0, 0
    spend_by: dict[str, int] = {}
    for cid in ranked:
        if len(out) == REQUIRED_CREATORS:
            break
        c = ds.creators[cid]
        left = REQUIRED_CREATORS - len(out) - 1
        if MIN_REGIONAL - regional > left and not c.regional_language:
            continue
        p = min(c.prices, key=lambda k: (spend_by.get(k, 0), c.prices[k]))
        if spend + c.prices[p] > BUDGET:
            continue
        out.append(Selection(cid, 1, p))
        spend += c.prices[p]
        spend_by[p] = spend_by.get(p, 0) + c.prices[p]
        regional += c.regional_language
    return out


def follower_count(ds: Dataset) -> list[Selection]:
    """What a brand does without analytics: biggest headline numbers first."""
    ranked = sorted((c for c in ds.creators if not is_excluded(ds, c)), key=lambda c: -ds.creators[c].followers)
    return _fill(ds, ranked)


def greedy_value(ds: Dataset) -> list[Selection]:
    """Genuine reach per rupee, one post each, ignoring audience overlap."""
    def value(cid):
        c = ds.creators[cid]
        return max(creator_reach(ds, cid, p, 1) / price for p, price in c.prices.items())
    ranked = sorted((c for c in ds.creators if not is_excluded(ds, c)), key=value, reverse=True)
    return _fill(ds, ranked)
