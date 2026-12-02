import csv
from pathlib import Path

from .models import PLATFORMS, CampaignResult, Creator, Dataset, FakeCheck
from .security import SanitizationError, valid_metric

KNOWN = {"creator_id", "handle", "followers", "engagement_rate", "language", "regional_language",
         "price_instagram", "price_youtube", "price_sharechat", "city_mix"}


def parse_followers(value: object) -> int:
    text = str(value).replace(",", "").strip().upper()
    if text.endswith(("K", "M")):
        return int(float(text[:-1]) * 1_000)
    return int(float(text))


def parse_rate(value: object) -> float:
    return float(str(value).strip().rstrip("%"))


def parse_bool(value: object) -> bool:
    return str(value).strip().lower() in {"yes", "true", "1"}


def parse_city_mix(value: object) -> dict[str, float]:
    mix = {}
    for part in str(value).split("|"):
        if part:
            city, _, share = part.partition(":")
            mix[city.strip().lower()] = float(share)
    return mix


def _rows(path: Path):
    with open(path, newline="", encoding="utf-8") as fh:
        reader = csv.DictReader(fh)
        for row in reader:
            yield reader.line_num, row


def load_creators(path: Path, rejected: list) -> dict[str, Creator]:
    creators: dict[str, Creator] = {}
    for line, row in _rows(path):
        try:
            prices = {p: int(row[f"price_{p}"]) for p in PLATFORMS if row.get(f"price_{p}")}
            creators[row["creator_id"]] = Creator(
                creator_id=row["creator_id"],
                handle=row["handle"],
                followers=parse_followers(row["followers"]),
                engagement_rate=parse_rate(row["engagement_rate"]),
                language=row["language"],
                regional_language=parse_bool(row["regional_language"]),
                prices=prices,
                city_mix=parse_city_mix(row["city_mix"]),
                extra={k: v for k, v in row.items() if k not in KNOWN and v},
            )
        except Exception:
            continue
    return creators


def load_fake_checks(path: Path, rejected: list) -> dict[str, FakeCheck]:
    out = {}
    for line, row in _rows(path):
        try:
            out[row["creator_id"]] = FakeCheck(row["creator_id"], valid_metric(row["fake_follower_pct"], maximum=100),
                                               row["verdict"].strip().lower())
        except SanitizationError as exc:
            rejected.append((path.name, line, str(exc)))
    return out


def load_campaigns(path: Path, rejected: list) -> dict[str, list[CampaignResult]]:
    out: dict[str, list[CampaignResult]] = {}
    for line, row in _rows(path):
        try:
            out.setdefault(row["creator_id"], []).append(CampaignResult(
                row["creator_id"], row["platform"].strip().lower(), int(row["posts"]),
                int(valid_metric(row["impressions"])), int(valid_metric(row["unique_reach"])),
                int(valid_metric(row["purchases"]))))
        except (SanitizationError, ValueError) as exc:
            rejected.append((path.name, line, str(exc)))
    return out


def load_overlap(path: Path, rejected: list) -> list[tuple[str, str, float]]:
    out = []
    for line, row in _rows(path):
        try:
            out.append((row["creator_a"], row["creator_b"], valid_metric(row["overlap"], maximum=1)))
        except SanitizationError as exc:
            rejected.append((path.name, line, str(exc)))
    return out


def load_dataset(directory: str | Path) -> Dataset:
    d = Path(directory)
    rejected: list = []
    return Dataset(
        creators=load_creators(d / "creators.csv", rejected),
        fake_checks=load_fake_checks(d / "fake_checks.csv", rejected),
        campaigns=load_campaigns(d / "campaigns.csv", rejected),
        overlap_rows=load_overlap(d / "overlap.csv", rejected),
        rejected=rejected,
    )
