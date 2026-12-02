# Borrowed Audiences: Veera Footwear

Veera Footwear is launching a limited-edition sneaker and wants to reach new buyers through creators.
There are 400 creators to choose from, but follower counts hide fake followers, weak engagement and
audiences that are really the same people.

## Your job
Pick exactly **15 creators**, give each **1–3 posts** and a **platform**, and maximise the number of
**unique, genuine** potential buyers reached, within the rules in [docs/reach-model.md](docs/reach-model.md).

Your portfolio is compared with the follower-count and greedy baselines in `baselines.py`.

Extra features are welcome (dashboards, sensitivity analysis, better explanations, a live studio
in `frontend/`). Keep the public API listed at the end of reach-model.md working.

## Data (`data/`, synthetic)
| File | What it holds |
|---|---|
| `creators.csv` | 400 creators: followers, engagement, language, prices per platform, city mix and agency notes |
| `overlap.csv` | Share of audience two creators have in common (0–1) |
| `fake_checks.csv` | Fake-follower audits for 80 creators |
| `campaigns.csv` | Past campaign results for 60 creators |

`data/large/` holds a 2,500-creator pool in the same format. The evaluator uses pools of this size too.

## Run
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
pytest
python -m veera_audiences.main data --csv portfolio.csv
python -m http.server 5174 --directory frontend    # campaign studio preview
```

## ElevenLabs (required for the final PR)
Implement `narrate()` in `src/veera_audiences/voice.py` and use it in the product, for example a
spoken portfolio briefing. Read the key from `ELEVENLABS_API_KEY` and never commit it.

## Rules
Use only synthetic data. Don't add real creator contact details, credentials or exploit payloads.
Submit through the pull request template.
