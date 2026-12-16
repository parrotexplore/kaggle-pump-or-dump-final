# Memecoins: Pump or Dump — final results, notebooks and runs

The competition, and plenty of other topics around machine learning and on-chain analysis, are discussed
in our chat. Come in and ask anything: https://t.me/BlockchainExploratorsChat

The data for the competition came from the Solana indexer by On-Chain Divers: https://onchaindivers.com

Everything behind the final standings of the Kaggle community competition
[Memecoins: Pump or Dump](https://www.kaggle.com/competitions/memecoins-pump-or-dump):
the notebook of every finalist, what it produced on each of the 14 final days, and a script
that recomputes the whole table from these files.

## The final in short

- Submissions froze on 30 November 2026, 23:59 UTC. One notebook version per participant went into the final.
- For 14 test days, 1–14 December 2026, every notebook was re-run from scratch in an offline sandbox
  on the data available up to that day and had to decide, for every token that migrated on the test day,
  whether to buy it and at which take-profit (`tp`).
- The day score is the profit of those decisions; the final score is the sum of the 14 day scores.
- 353 notebooks took part, 4,068 test tokens in total.

## What is here

| Path | Content |
|---|---|
| `standings/final.csv` | place, participant, total, the 14 day scores, scored version, upload time |
| `standings/daily/<day>.csv` | every participant's status, score, number of buys and runtime for that day |
| `notebooks/<place>_<participant>/notebook.ipynb` | the scored notebook exactly as it was uploaded |
| `notebooks/<place>_<participant>/meta.json` | the same participant's row as JSON |
| `runs/<day>/<participant>/submission.csv` | the decisions the notebook produced on that day |
| `runs/<day>/<participant>/executed.ipynb` | the notebook after the run, with its outputs |
| `runs/<day>/<participant>/result.json` | status, score, buys, runtime |
| `data/solution/<day>.csv` | ground truth for the day: `max_x` and `final_x` per token |
| `scoring/score.py` | recomputes every day score and the final table |

Participants appear under their Kaggle username. Those who did not link a Kaggle account
appear under an anonymous code (`anon-xxxxxx`).

## Scoring rule

For every test token the notebook writes `tp`:

- `tp = 0` — skip, profit 0;
- `3 <= tp <= 100` — buy one unit, costs are 0.3 of the stake:
  - if `max_x >= tp`, the take-profit is hit and the profit is `tp - 1 - 0.3`;
  - otherwise the position is closed one hour after entry and the profit is `max(final_x - 1 - 0.3, -1)`.

A run that failed, timed out or wrote an invalid file scores 0 for that day.
Ties are broken by the earlier upload time of the scored version.

## Check it yourself

```
python scoring/score.py
```

prints the number of day results checked and the number of mismatches with `standings/` (expected: 0).

## Run a notebook yourself

Every run in this repository was made in Kaggle's own Docker image for Python notebooks,
[`gcr.io/kaggle-images/python:v170`](https://github.com/Kaggle/docker-python), with no internet access,
4 CPU threads, 31 GB of memory and a one-hour limit. The competition data was mounted at the same path
Kaggle uses, so the notebooks run without edits:

```
docker run --rm --network none --cpus 4 -m 31g \
  -v /path/to/competition/data:/kaggle/input/competitions/memecoins-pump-or-dump:ro \
  -v "$PWD/work":/kaggle/working -w /kaggle/working \
  gcr.io/kaggle-images/python:v170 \
  timeout 3600 jupyter nbconvert --to notebook --execute notebook.ipynb --output executed.ipynb
```

Put `notebook.ipynb` into `work/` first; the notebook writes `submission.csv` there.

The same notebooks should also run on Kaggle itself: add the competition as an input to a Kaggle notebook
and run it there.

## Notes

- Intermediate files the notebooks wrote while running (feature caches, saved models) are not included;
  they are reproduced by running the notebook.
- Training and test data are on the competition's Data page; see `data/README.md`.
- Each notebook is the work of its author and is published here as submitted.
