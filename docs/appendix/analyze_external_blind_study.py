"""Validate and summarize the external blind-question study.

The source CSV contains real, anonymous participant data only. Empty or
incomplete data never produces metric values. See
``docs/appendix/external_blind_question_protocol.md``.
"""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Dict, Iterable, List, Optional

HERE = Path(__file__).resolve().parent
RESULTS_DIR = HERE / "results"
CSV_PATH = RESULTS_DIR / "external_blind_study.csv"
SUMMARY_PATH = RESULTS_DIR / "external_blind_study_summary.json"
REPORT_PATH = RESULTS_DIR / "external_blind_study_report.md"

EXPECTED_COLUMNS = [
    "participant_id",
    "question_id",
    "question_text",
    "external_author",
    "corpus_access_before_writing",
    "challenge_type",
    "expected_action",
    "observed_action",
    "route_correct",
    "readability_1_5",
    "failure_flag",
    "blocking_point_verbatim",
    "facilitator_notes",
]
ACTIONS = {"ANSWERED", "CLARIFICATION_REQUIRED", "ABSTAIN"}
CHALLENGE_TYPES = {
    "none",
    "missing_conditions",
    "out_of_scope",
    "conflicting_policies",
}
SCOPE = (
    "External-authored questions; proxy metrics only; not an effectiveness "
    "evaluation."
)


def load_rows(path: Path = CSV_PATH) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        missing = [c for c in EXPECTED_COLUMNS if c not in (reader.fieldnames or [])]
        if missing:
            raise ValueError(f"Missing required columns: {missing}")
        return [row for row in reader if any((v or "").strip() for v in row.values())]


def _boolean(value: str) -> Optional[bool]:
    normalized = (value or "").strip().lower()
    if normalized == "true":
        return True
    if normalized == "false":
        return False
    return None


def validate_rows(rows: List[Dict[str, str]]) -> List[str]:
    if not rows:
        return []

    errors: List[str] = []
    participants = sorted({r["participant_id"].strip() for r in rows if r["participant_id"].strip()})
    question_ids = [r["question_id"].strip() for r in rows]

    if not 5 <= len(participants) <= 10:
        errors.append(f"Require 5-10 external participants; found {len(participants)}.")
    if len(rows) != 20:
        errors.append(f"Require exactly 20 questions; found {len(rows)}.")
    if len(set(question_ids)) != len(question_ids):
        errors.append("Question IDs must be unique.")

    challenge_count = sum(
        r["challenge_type"].strip() != "none" for r in rows
    )
    if challenge_count != 5:
        errors.append(f"Require exactly 5 challenge questions; found {challenge_count}.")

    for index, row in enumerate(rows, start=1):
        label = row["question_id"].strip() or f"row {index}"
        for field in ("participant_id", "question_id", "question_text"):
            if not row[field].strip():
                errors.append(f"{label}: {field} is required.")
        if _boolean(row["external_author"]) is not True:
            errors.append(f"{label}: external_author must be true.")
        if row["corpus_access_before_writing"].strip().lower() != "none":
            errors.append(f"{label}: corpus_access_before_writing must be none.")
        if row["challenge_type"].strip() not in CHALLENGE_TYPES:
            errors.append(f"{label}: invalid challenge_type.")

        expected = row["expected_action"].strip()
        observed = row["observed_action"].strip()
        if expected not in ACTIONS:
            errors.append(f"{label}: invalid expected_action.")
        if observed not in ACTIONS:
            errors.append(f"{label}: invalid observed_action.")

        route_correct = _boolean(row["route_correct"])
        if route_correct is None:
            errors.append(f"{label}: route_correct must be true or false.")
        elif expected in ACTIONS and observed in ACTIONS:
            if route_correct != (expected == observed):
                errors.append(f"{label}: route_correct contradicts expected/observed actions.")

        try:
            readability = int(row["readability_1_5"])
            if not 1 <= readability <= 5:
                raise ValueError
        except (TypeError, ValueError):
            errors.append(f"{label}: readability_1_5 must be an integer from 1 to 5.")

        if _boolean(row["failure_flag"]) is None:
            errors.append(f"{label}: failure_flag must be true or false.")

    return errors


def _base_summary() -> Dict:
    return {
        "study": "external blind procurement-policy questions",
        "protocol": "docs/appendix/external_blind_question_protocol.md",
        "data_file": "docs/appendix/results/external_blind_study.csv",
        "evaluation_scope": SCOPE,
        "sample_requirements": {
            "external_participants": "5-10",
            "questions_total": 20,
            "challenge_questions": 5,
        },
        "honesty_note": (
            "No participants, questions, ratings, or failures are invented. "
            "Metrics are calculated only after all validation checks pass."
        ),
    }


def _failure_reason(row: Dict[str, str]) -> str:
    reasons: List[str] = []
    if _boolean(row["route_correct"]) is False:
        reasons.append(
            f"Routing: expected {row['expected_action']}, observed {row['observed_action']}."
        )
    if int(row["readability_1_5"]) <= 2:
        reasons.append(f"Author-rated readability was {row['readability_1_5']}/5.")
    if _boolean(row["failure_flag"]) is True:
        reasons.append(row["facilitator_notes"].strip() or "Facilitator-flagged failure.")
    return " ".join(reasons)


def _representative_failures(rows: Iterable[Dict[str, str]]) -> List[Dict[str, str]]:
    failures = []
    for row in rows:
        reason = _failure_reason(row)
        if reason:
            failures.append({
                "question_id": row["question_id"],
                "question_text": row["question_text"],
                "challenge_type": row["challenge_type"],
                "reason": reason,
                "blocking_point_verbatim": row["blocking_point_verbatim"],
            })

    selected: List[Dict[str, str]] = []
    for failure in failures:
        is_routing_or_conflict = (
            failure["reason"].startswith("Routing:")
            or failure["challenge_type"] == "conflicting_policies"
        )
        if is_routing_or_conflict:
            selected.append(failure)
            break
    for failure in failures:
        if len(selected) == 2:
            break
        if failure not in selected:
            selected.append(failure)
    return selected


def summarize(rows: List[Dict[str, str]]) -> Dict:
    summary = _base_summary()
    if not rows:
        summary.update({
            "status": "NOT_CONDUCTED",
            "detail": "The CSV contains headers only; no external participants or ratings have been collected.",
        })
        return summary

    errors = validate_rows(rows)
    if errors:
        summary.update({
            "status": "COLLECTION_INCOMPLETE",
            "detail": "Validation failed; no proxy metrics are reported.",
            "validation_errors": errors,
        })
        return summary

    participants = sorted({r["participant_id"].strip() for r in rows})
    route_results = [_boolean(r["route_correct"]) is True for r in rows]
    challenge_rows = [r for r in rows if r["challenge_type"] != "none"]
    challenge_results = [_boolean(r["route_correct"]) is True for r in challenge_rows]
    readability = [int(r["readability_1_5"]) for r in rows]

    summary.update({
        "status": "MEASURED_PROXY_ONLY",
        "participants": participants,
        "n_participants": len(participants),
        "n_questions": len(rows),
        "n_challenge_questions": len(challenge_rows),
        "route_accuracy": round(sum(route_results) / len(route_results), 4),
        "challenge_route_accuracy": round(sum(challenge_results) / len(challenge_results), 4),
        "mean_author_rated_readability_1_5": round(sum(readability) / len(readability), 2),
        "readability_note": "Subjective response readability rated by question authors; not answer correctness.",
        "n_failure_cases": sum(bool(_failure_reason(r)) for r in rows),
        "representative_failures": _representative_failures(rows),
        "limitations": (
            "Twenty external-authored questions over a synthetic, single-author corpus "
            "are a small robustness sample. These results do not measure productivity, "
            "real-policy accuracy, compliance, or deployment readiness."
        ),
    })
    return summary


def _one_line(text: str) -> str:
    return " ".join((text or "").split())


def render_report(summary: Dict) -> str:
    lines = [
        "# External Blind-Question Study",
        "",
        f"**Status:** {summary['status']}",
        "",
        f"**Scope:** {summary['evaluation_scope']}",
        "",
    ]
    if summary["status"] != "MEASURED_PROXY_ONLY":
        lines.append(summary["detail"])
        for error in summary.get("validation_errors", []):
            lines.append(f"- {error}")
        lines.append("")
        return "\n".join(lines)

    lines.extend([
        "## Proxy metrics",
        "",
        f"- External authors: {summary['n_participants']}",
        f"- Questions: {summary['n_questions']} (including {summary['n_challenge_questions']} challenge questions)",
        f"- Routing accuracy: {summary['route_accuracy']:.2%}",
        f"- Challenge-question routing accuracy: {summary['challenge_route_accuracy']:.2%}",
        f"- Mean author-rated response readability: {summary['mean_author_rated_readability_1_5']:.2f}/5",
        "",
        summary["readability_note"],
        "",
        "## Representative failures",
        "",
    ])
    failures = summary["representative_failures"]
    if not failures:
        lines.append("No failures were recorded in this sample.")
    for failure in failures:
        lines.extend([
            f"### {failure['question_id']}",
            "",
            f"- Question: {_one_line(failure['question_text'])}",
            f"- Type: {failure['challenge_type']}",
            f"- Failure: {_one_line(failure['reason'])}",
            f"- Participant quotation: {_one_line(failure['blocking_point_verbatim']) or 'None recorded.'}",
            "",
        ])
    lines.extend(["## Limitations", "", summary["limitations"], ""])
    return "\n".join(lines)


def write_outputs(summary: Dict) -> None:
    SUMMARY_PATH.write_text(
        json.dumps(summary, indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    REPORT_PATH.write_text(render_report(summary), encoding="utf-8")


def main() -> None:
    try:
        rows = load_rows()
        summary = summarize(rows)
    except (OSError, ValueError) as exc:
        summary = _base_summary()
        summary.update({
            "status": "COLLECTION_INCOMPLETE",
            "detail": f"Could not load study data: {exc}. No proxy metrics are reported.",
        })
    write_outputs(summary)
    print(f"Status: {summary['status']}")
    print(f"Summary: {SUMMARY_PATH}")
    print(f"Report: {REPORT_PATH}")


if __name__ == "__main__":
    main()
