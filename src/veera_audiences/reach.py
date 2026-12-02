from .models import Creator, Dataset, Selection

PLATFORM_REACH = {"instagram": 1.00, "youtube": 1.15, "sharechat": 0.90}
POST_MULTIPLIER = {1: 1.0, 2: 1.6, 3: 1.9}
UNCHECKED_FAKE_PRIOR = 0.20
FAKE_EXCLUDE_AT = 0.40


def fake_rate(ds: Dataset, cid: str) -> float:
    check = ds.fake_checks.get(cid)
    return check.fake_follower_pct / 100 if check else 0.0


def is_excluded(ds: Dataset, cid: str) -> bool:
    return fake_rate(ds, cid) >= 0.5


def base_reach(ds: Dataset, c: Creator, platform: str, posts: int) -> float:
    genuine = c.followers * (1 - fake_rate(ds, c.creator_id))
    return genuine * min(1.0, 4 * c.engagement_rate) * PLATFORM_REACH[platform] * posts


def calibration(ds: Dataset, c: Creator) -> float:
    results = ds.campaigns.get(c.creator_id)
    if not results:
        return 1.0
    ratios = [r.impressions / base_reach(ds, c, r.platform, r.posts) for r in results]
    return sum(ratios) / len(ratios)


def creator_reach(ds: Dataset, cid: str, platform: str, posts: int) -> float:
    c = ds.creators[cid]
    return base_reach(ds, c, platform, posts) * calibration(ds, c)


def cost(ds: Dataset, s: Selection) -> int:
    prices = ds.creators[s.creator_id].prices
    return prices.get(s.platform, min(prices.values())) * s.posts


def unique_reach(ds: Dataset, selections: list[Selection]) -> float:
    total, previous = 0.0, None
    for s in selections:
        r = creator_reach(ds, s.creator_id, s.platform, s.posts)
        shared = ds.overlap(s.creator_id, previous) if previous else 0.0
        total += r * (1 - shared)
        previous = s.creator_id
    return total
