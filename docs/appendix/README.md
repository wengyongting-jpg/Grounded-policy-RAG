# Appendix: unexecuted human studies

This appendix preserves two study protocols, their validators, and empty data
templates. **Neither study has been conducted.** The CSVs contain headers only,
and the generated summaries report a not-conducted status with no participant
metrics. Nothing here is evidence of measured user value.

## Contents

- `user_study_protocol.md` — proposed task-completion-time study.
- `external_blind_question_protocol.md` — proposed external blind-question study.
- `analyze_user_study.py` and `analyze_external_blind_study.py` — validators that
  aggregate real rows only and never invent missing results.
- `results/` — header-only CSVs and the corresponding not-conducted outputs.

## Re-run the validators

From the repository root:

```bash
py -3 docs/appendix/analyze_user_study.py
py -3 docs/appendix/analyze_external_blind_study.py
```

While the CSVs remain empty, these commands regenerate not-conducted outputs;
they do not produce participant metrics.

## Frozen historical metadata

`evaluation/results/frozen/comparison.json` retains the pre-archive study paths
as historical metadata. Those frozen bytes are intentionally unchanged so the
published `SHA256SUMS` remain valid. Current protocols, scripts, and data live
under `docs/appendix/`.
