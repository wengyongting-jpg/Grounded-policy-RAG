# Grounded Policy Assistant

[![CI](https://github.com/wengyongting-jpg/individual/actions/workflows/ci.yml/badge.svg)](https://github.com/wengyongting-jpg/individual/actions/workflows/ci.yml)

A procurement-policy assistant that **decides before it generates**: retrieval and
deterministic thresholds choose answer / clarify / abstain, and the model only
writes when the evidence gate opens. Every answer must cite retrieved text.

**Research / course repository — not a product.** This is a PE6201 project with a
synthetic, single-author corpus and no user interface or production deployment.

## Run in 30 seconds

```bash
py -3 -m pip install -r requirements.txt
py -3 -m pytest -q                        # 11 tests
py -3 evaluation/compare.py --use-frozen  # reproduce the published numbers
```

## Evaluation card

| Item | Value |
|---|---|
| Corpus | 16 synthetic policy docs (15 current + 1 superseded edition) |
| Frozen test set | 22 cases: 5 normal, 5 boundary, 5 ambiguous, 5 insufficient, 2 conflict/superseded |
| Calibration | 90 separate questions; thresholds frozen before test |
| Deterministic action correctness | 22/22 (majority and keyword baselines: 54.5%) |
| Evidence grounding | 17/17 (keyword baseline top-3: 100%, top-1: 64.7%) |
| Citation-grounded answer correctness | 10/12 = 83.33% |
| Known failures | TC21 (superseded edition not disclosed), TC22 (conflict not disclosed) |
| Model cost | US$0.004831 for 15 calls (gpt-4o-mini, one executed run) |

Every number above is recomputed from `evaluation/results/frozen/` by
`evaluation/compare.py`; the frozen files carry `SHA256SUMS`.

## Evidence you can inspect

- `evaluation/results/frozen/` — executed model output, scoring and comparison, with `SHA256SUMS`.
- `evaluation/results/human_grading.csv` — human grades for the 12 answerable cases.
- `docs/failure_analysis.md` — the two failures, not only the wins.

## Reproduce a new run

```bash
py -3 evaluation/run_rag.py       # writes results/runs/<timestamp>/, never overwrites frozen/
py -3 evaluation/evaluate.py --results evaluation/results/runs/<timestamp>/rag_results.json
py -3 evaluation/compare.py       # reads the newest local run
```

Without an API key the run records `PENDING_EXECUTION`. In that state
`compare.py` prints **N/A (no model run)** and refuses to report the primary
metric, rather than reading a stale grading snapshot.

## Known limits

- Synthetic, single-author corpus: results do not establish real-policy performance.
- 83.33% rests on 12 answerable cases; one case moves it by 8.3 points.
- TF-IDF only; BM25/embedding baselines are not measured yet.
- Neither human study has been conducted: the task-time protocol
  (`docs/user_study_protocol.md`) and external blind-question protocol
  (`docs/external_blind_question_protocol.md`) have header-only CSVs and report no
  participant metrics.
- Numbers come from one executed model run.

## Documentation

- `docs/` — methodology, failures, product north star and decision retrospective.

## Module 2 — Text-to-SQL

The JOIN-path agent is kept in a separate, currently private repository and is not
vendored here.

## License

MIT — see [LICENSE](LICENSE).
