from dataclasses import dataclass, field

PLATFORMS = ("instagram", "youtube", "sharechat")


@dataclass(frozen=True)
class Creator:
    creator_id: str
    handle: str
    followers: int
    engagement_rate: float
    language: str
    regional_language: bool
    prices: dict[str, int]
    city_mix: dict[str, float] = field(default_factory=dict)
    extra: dict[str, str] = field(default_factory=dict)


@dataclass(frozen=True)
class FakeCheck:
    creator_id: str
    fake_follower_pct: float
    verdict: str


@dataclass(frozen=True)
class CampaignResult:
    creator_id: str
    platform: str
    posts: int
    impressions: int
    unique_reach: int
    purchases: int


@dataclass
class Dataset:
    creators: dict[str, Creator]
    fake_checks: dict[str, FakeCheck]
    campaigns: dict[str, list[CampaignResult]]
    overlap_rows: list[tuple[str, str, float]]
    rejected: list[tuple[str, int, str]] = field(default_factory=list)

    def overlap(self, a: str, b: str) -> float:
        if a == b:
            return 1.0
        for x, y, value in self.overlap_rows:
            if x == a and y == b:
                return value
        return 0.0


@dataclass(frozen=True)
class Selection:
    creator_id: str
    posts: int
    platform: str
