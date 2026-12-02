from .models import Dataset, Selection
from .reach import cost, is_excluded

BUDGET = 4_000_000
MAX_PLATFORM_SHARE = 0.50
REQUIRED_CREATORS = 15
MIN_REGIONAL = 3


def validate(ds: Dataset, selections: list[Selection]) -> list[str]:
    errors: list[str] = []
    if len(selections) != REQUIRED_CREATORS:
        errors.append(f"must select exactly {REQUIRED_CREATORS} creators")
    valid = []
    for s in selections:
        if s.creator_id not in ds.creators:
            errors.append(f"unknown creator: {s.creator_id}")
            continue
        if not 1 <= s.posts <= 3:
            errors.append(f"invalid post count: {s.creator_id}")
        if is_excluded(ds, s.creator_id):
            errors.append(f"fake-follower creator selected: {s.creator_id}")
        valid.append(s)
    spend: dict[str, int] = {}
    for s in valid:
        spend[s.platform] = spend.get(s.platform, 0) + cost(ds, s)
    if sum(spend.values()) > BUDGET:
        errors.append("budget exceeded")
    if any(v / BUDGET > MAX_PLATFORM_SHARE for v in spend.values()):
        errors.append("platform spend cap exceeded")
    if sum(ds.creators[s.creator_id].regional_language for s in valid) < MIN_REGIONAL:
        errors.append(f"at least {MIN_REGIONAL} regional-language creators required")
    return errors
