from .models import Dataset, Selection
from .reach import creator_reach, is_excluded
from .validation import BUDGET, MAX_PLATFORM_SHARE, REQUIRED_CREATORS


class PortfolioOptimizer:
    BUDGET = BUDGET
    MAX_PLATFORM_SHARE = MAX_PLATFORM_SHARE
    REQUIRED_CREATORS = REQUIRED_CREATORS

    def select(self, ds: Dataset) -> list[Selection]:
        def best_platform(cid: str) -> str:
            prices = ds.creators[cid].prices
            return min(prices, key=prices.get)

        def value(cid: str) -> float:
            p = best_platform(cid)
            return creator_reach(ds, cid, p, 1) / ds.creators[cid].prices[p]

        ranked = sorted((c for c in ds.creators if not is_excluded(ds, c)), key=value, reverse=True)
        selected: list[Selection] = []
        spend = 0
        for cid in ranked:
            if len(selected) == REQUIRED_CREATORS:
                break
            p = best_platform(cid)
            price = ds.creators[cid].prices[p]
            if spend + price > BUDGET:
                continue
            selected.append(Selection(cid, 1, p))
            spend += price
        return selected
