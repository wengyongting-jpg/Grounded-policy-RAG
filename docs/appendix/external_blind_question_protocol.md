# External Blind-Question Study Protocol

> **Status: NOT CONDUCTED.** No external participants have been recruited and no
> study questions or ratings have been collected. The CSV contains headers only.
> This study reports proxy metrics for routing and response readability; it is not
> an effectiveness evaluation and must not be used to claim productivity, policy
> compliance, or real-world answer accuracy.

## 1. Scope and required sample

- Recruit **5–10 external participants** who did not author, review, or edit the
  policy corpus and have not seen its documents or file structure.
- Collect **20 questions in total**, not 20 per participant.
- Exactly **5 of the 20** are challenge questions covering missing conditions,
  out-of-scope requests, or conflicting policies. The other 15 are ordinary
  procurement-policy questions drawn from the participants' own experience.
- Participants write questions **blind**: they must not inspect the corpus,
  retrieval output, ground truth, thresholds, or previous system answers first.
- Participant IDs are anonymous (`P01`, `P02`, ...). Do not record names, email
  addresses, employers, or other identifying information in the committed CSV.

This is a small, external-authored robustness probe. It does not replace the
separate task-time protocol in `docs/appendix/user_study_protocol.md`.

## 2. Collection procedure

1. Before any corpus access, obtain the participant's confirmation that they are
   external to corpus authorship and will write without seeing the corpus.
2. Assign a question quota. Across all participants, the final dataset must
   contain 20 unique questions and exactly five challenge questions.
3. Record the wording exactly as written. Do not repair grammar, add missing
   amounts, or make an ambiguous question answerable.
4. After all questions are frozen, a facilitator inspects the corpus and records
   `expected_action`: `ANSWERED`, `CLARIFICATION_REQUIRED`, or `ABSTAIN`.
   The facilitator must not change the question to fit the expected route.
5. Run each frozen question through the same pinned system configuration and
   record `observed_action` and the returned response.
6. Set `route_correct=true` only when expected and observed actions match. For a
   conflict case, a response that picks one side without disclosing the conflict
   is a failure even if its route matches; set `failure_flag=true` and explain why.
7. Ask the question author to rate the **system response's readability** from 1
   (unusable) to 5 (immediately understandable). This is a subjective proxy, not
   answer correctness.
8. Record the author's most important sticking point verbatim. Do not convert it
   into facilitator interpretation; use `facilitator_notes` for interpretation.

## 3. Data file

Record rows in `docs/appendix/results/external_blind_study.csv`:

| Column | Required value / meaning |
|---|---|
| `participant_id` | Anonymous external author ID |
| `question_id` | Unique ID such as `BQ01` |
| `question_text` | Exact externally authored wording |
| `external_author` | `true`; participant confirms independence from corpus authorship |
| `corpus_access_before_writing` | Must be `none` |
| `challenge_type` | `none`, `missing_conditions`, `out_of_scope`, or `conflicting_policies` |
| `expected_action` | Route assigned after corpus inspection |
| `observed_action` | Route returned by the pinned system |
| `route_correct` | `true` or `false`; must match expected vs observed |
| `readability_1_5` | Question author's integer rating, 1–5 |
| `failure_flag` | `true` for any additional disclosed failure, otherwise `false` |
| `blocking_point_verbatim` | Participant's exact sticking-point wording, if any |
| `facilitator_notes` | Conflict nondisclosure, evidence issue, or other context |

The existing `user_study_results.csv` is intentionally unchanged: it belongs to
the different manual-vs-RAG task-time study.

## 4. Analysis and reporting

Run:

```bash
py -3 docs/appendix/analyze_external_blind_study.py
```

The script writes:

- `docs/appendix/results/external_blind_study_summary.json`
- `docs/appendix/results/external_blind_study_report.md`

It refuses to calculate metrics unless all sample and schema requirements pass.
An empty or incomplete CSV produces `NOT_CONDUCTED` or `COLLECTION_INCOMPLETE`,
never zeroes or fabricated scores.

A completed report contains:

- number of external authors and questions;
- routing accuracy overall and for the five challenge questions;
- mean author-rated readability, explicitly labelled subjective;
- up to two representative failures, including at least one routing/conflict
  failure when present, with exact question wording and participant quotation;
- the statement **“external-authored questions; proxy metrics only; not an
  effectiveness evaluation.”**

Failures are reported as found. Do not delete difficult questions, rerun until
the output improves, or replace participant wording to make the result look
better.

## 5. What would still be unproven

Even after collection, this study would not establish real-user productivity,
organizational policy accuracy, procurement compliance, or deployment readiness.
The corpus remains synthetic and single-author, and 20 externally authored
questions are a small robustness sample rather than a representative benchmark.
