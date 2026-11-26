"""Rule-based first-pass advisor for choosing an appropriate solution type.

This tool does not prove that a project needs AI. It records simple requirement
signals and recommends a starting approach for a delivery team to validate.
It uses only the Python standard library.
"""

from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from pathlib import Path
from typing import Sequence


# The categories reflect this working definition:
# - AI is the broad field of systems that perform tasks associated with
#   perception, prediction, reasoning, or language.
# - ML is a part of AI that learns patterns from examples instead of relying
#   only on hand-written rules.
# - Deep Learning is ML that uses multi-layer neural networks; it is useful
#   for complex inputs such as product photos.
# - Generative AI creates or transforms content such as text. For policy
#   answers, retrieval-augmented generation (RAG) can ground responses in
#   approved source documents, but still needs evaluation and safeguards.
# Analytics/BI reports and explores data; it can be valuable without being AI.


NO_AI = "No AI (rules/code)"
ANALYTICS = "Analytics/BI"
CLASSICAL_ML = "Classical ML"
DEEP_LEARNING = "Deep Learning"
GENERATIVE_AI = "Generative AI"


@dataclass(frozen=True)
class Requirement:
    """A business request and yes/no signals used by the decision function."""

    key: str
    name: str
    fixed_rules_possible: bool
    needs_learning_from_data: bool
    unstructured_input: bool
    needs_generated_content: bool
    data_available: bool
    needs_aggregate_or_trend_analysis: bool
    image_input: bool
    required_data: str
    success_measure: str
    risks: str
    first_next_step: str
    is_extension: bool = False

    def __post_init__(self) -> None:
        if not self.key.strip() or not self.name.strip():
            raise ValueError("Each requirement needs a non-empty key and name.")
        boolean_fields = (
            "fixed_rules_possible",
            "needs_learning_from_data",
            "unstructured_input",
            "needs_generated_content",
            "data_available",
            "needs_aggregate_or_trend_analysis",
            "image_input",
            "is_extension",
        )
        for field_name in boolean_fields:
            if type(getattr(self, field_name)) is not bool:
                raise TypeError(f"{field_name} must be True or False.")
        if self.image_input and not self.unstructured_input:
            raise ValueError("Image input must also be marked as unstructured.")
        for field_name in (
            "required_data",
            "success_measure",
            "risks",
            "first_next_step",
        ):
            if not getattr(self, field_name).strip():
                raise ValueError(f"{field_name} cannot be empty.")


@dataclass(frozen=True)
class Assessment:
    requirement: Requirement
    decision: str
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class LifecycleStage:
    stage: str
    task: str
    role: str


REQUIREMENTS: tuple[Requirement, ...] = (
    Requirement(
        key="R1",
        name="Validate PAN number format",
        fixed_rules_possible=True,
        needs_learning_from_data=False,
        unstructured_input=False,
        needs_generated_content=False,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="A PAN string supplied by the user",
        success_measure="Correctly accept valid formats and reject malformed ones",
        risks="Format validation does not prove that a PAN was issued or is active.",
        first_next_step="Confirm the accepted format and distinguish syntax checks from issuer verification.",
    ),
    Requirement(
        key="R2",
        name="Predict which customers will cancel next month",
        fixed_rules_possible=False,
        needs_learning_from_data=True,
        unstructured_input=False,
        needs_generated_content=False,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="Historical customer features and cancellation outcomes with dates",
        success_measure="Recall and precision in the top-risk group, measured on a later time period",
        risks="Label leakage, class imbalance, and unfair treatment can make a useful-looking score harmful.",
        first_next_step="Define cancellation and the intervention window, then audit labels and feature timestamps.",
    ),
    Requirement(
        key="R3",
        name="Summarise long support emails",
        fixed_rules_possible=False,
        needs_learning_from_data=False,
        unstructured_input=True,
        needs_generated_content=True,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="A permissioned, redacted sample of support emails and human-written summaries",
        success_measure="Useful summaries with no material omission or invented commitments",
        risks="Emails may contain personal information; summaries can omit key facts or invent details.",
        first_next_step="Agree on a short summary template and create a redacted evaluation set for agent review.",
    ),
    Requirement(
        key="R4",
        name="Detect defects in product photos",
        fixed_rules_possible=False,
        needs_learning_from_data=True,
        unstructured_input=True,
        needs_generated_content=False,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=True,
        required_data="Representative product photos labeled by defect type and acceptable condition",
        success_measure="Defect-specific recall and false-negative rate on unseen production photos",
        risks="Lighting, camera, and product changes can cause missed defects; labels may be inconsistent.",
        first_next_step="Agree on a defect taxonomy and sample images across products, shifts, and camera conditions.",
    ),
    Requirement(
        key="R5",
        name="Calculate GST on an invoice",
        fixed_rules_possible=True,
        needs_learning_from_data=False,
        unstructured_input=False,
        needs_generated_content=False,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="Invoice line amounts, applicable tax category, and approved tax-rate table",
        success_measure="Reconciled tax and total using approved rate and rounding rules",
        risks="Incorrect or outdated tax tables and rounding rules create deterministic errors.",
        first_next_step="Confirm jurisdiction, rate source, effective dates, and line-level rounding policy.",
    ),
    Requirement(
        key="R6",
        name="Forecast weekly product demand",
        fixed_rules_possible=False,
        needs_learning_from_data=True,
        unstructured_input=False,
        needs_generated_content=False,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="Dated product sales, stock-outs, promotions, and relevant calendar effects",
        success_measure="Forecast error by product and horizon against a seasonal-naive baseline",
        risks="Stock-outs hide true demand; promotions and new products can shift patterns.",
        first_next_step="Check history coverage and stock-out records, then agree the forecast horizon and baseline.",
    ),
    Requirement(
        key="R7",
        name="Answer employee questions from the HR policy PDF",
        fixed_rules_possible=False,
        needs_learning_from_data=False,
        unstructured_input=True,
        needs_generated_content=True,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="Current, approved HR policy PDFs with version, owner, and access metadata",
        success_measure="Answers are supported by correct policy passages and abstain when evidence is missing",
        risks="Outdated policies, access-control leaks, and unsupported answers can affect employee decisions.",
        first_next_step="Inventory approved policy versions and define access rules, citations, and escalation topics.",
    ),
    Requirement(
        key="R8",
        name="Sort invoices by amount",
        fixed_rules_possible=True,
        needs_learning_from_data=False,
        unstructured_input=False,
        needs_generated_content=False,
        data_available=True,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="A validated numeric invoice amount for each invoice",
        success_measure="Invoices appear in the requested ascending or descending order",
        risks="Missing values, mixed currencies, or inconsistent amount fields can produce misleading order.",
        first_next_step="Confirm the amount field, currency handling, and how missing values should be ordered.",
    ),
    Requirement(
        key="EXT-01",
        name="Show monthly sales trends by region",
        fixed_rules_possible=False,
        needs_learning_from_data=False,
        unstructured_input=False,
        needs_generated_content=False,
        data_available=True,
        needs_aggregate_or_trend_analysis=True,
        image_input=False,
        required_data="Dated sales transactions with consistent product and region dimensions",
        success_measure="Reconciled monthly totals with clear filters and refresh dates",
        risks="Inconsistent region definitions or late-arriving data can make trends unreliable.",
        first_next_step="Agree on sales definitions, region mapping, and the dashboard audience.",
        is_extension=True,
    ),
    Requirement(
        key="EXT-02",
        name="Route incoming support tickets to the right team",
        fixed_rules_possible=False,
        needs_learning_from_data=True,
        unstructured_input=True,
        needs_generated_content=False,
        data_available=False,
        needs_aggregate_or_trend_analysis=False,
        image_input=False,
        required_data="Historical ticket text paired with the team that resolved each ticket",
        success_measure="Top-team accuracy and routing time, compared with current manual triage",
        risks="No labeled routing history is currently available; team ownership and ticket language may change.",
        first_next_step="Export a permissioned ticket sample and label a representative set with the receiving teams.",
        is_extension=True,
    ),
)


def decide(requirement: Requirement) -> Assessment:
    """Choose the simplest suitable category and explain the decision."""

    if requirement.fixed_rules_possible:
        decision = NO_AI
        reasons = [
            "The requirement can be met with deterministic rules or ordinary code, so a trained model adds complexity without a stated benefit."
        ]
    elif requirement.needs_generated_content:
        decision = GENERATIVE_AI
        reasons = [
            "The outcome requires creating or transforming natural-language content; use a grounded workflow when answers must follow source documents."
        ]
    elif requirement.image_input:
        decision = DEEP_LEARNING
        reasons = [
            "The input is visual and the task must learn defect patterns from examples, which is a computer-vision use case suited to deep learning."
        ]
    elif requirement.needs_learning_from_data:
        decision = CLASSICAL_ML
        reasons = [
            "The outcome must be inferred from historical examples rather than fully specified by fixed rules; structured features or text labels can support a classical ML baseline."
        ]
    elif requirement.needs_aggregate_or_trend_analysis:
        decision = ANALYTICS
        reasons = [
            "The request is to aggregate and inspect historical measures; a BI model, SQL, and clear metric definitions are sufficient without model training."
        ]
    else:
        decision = NO_AI
        reasons = [
            "The stated requirement does not establish a need for learned predictions, visual perception, generated content, or advanced analytics; start with ordinary code."
        ]

    if requirement.data_available:
        reasons.append(
            "The required data is marked available; verify its quality, permissions, and representativeness before implementation."
        )
    elif decision != NO_AI:
        reasons.append(
            "The required data is not yet available, so this is a target solution category rather than a go-ahead to train or deploy."
        )

    return Assessment(requirement=requirement, decision=decision, reasons=tuple(reasons))


def assess_all(requirements: Sequence[Requirement] = REQUIREMENTS) -> list[Assessment]:
    """Assess each requirement and reject duplicate identifiers."""

    keys = [requirement.key for requirement in requirements]
    if len(keys) != len(set(keys)):
        raise ValueError("Requirement keys must be unique.")
    return [decide(requirement) for requirement in requirements]


def build_lifecycle_map(assessment: Assessment) -> tuple[LifecycleStage, ...]:
    """Return five delivery stages for each non-rule-only recommendation."""

    if assessment.decision == NO_AI:
        return ()

    requirement = assessment.requirement
    name = requirement.name
    if assessment.decision == ANALYTICS:
        model_task = (
            f"Build a SQL aggregation and dashboard for {name.lower()}, then reconcile totals against source records."
        )
        model_role = "Analytics Engineer"
        deploy_task = "Publish the dashboard with agreed filters, access controls, and a documented refresh schedule."
        deploy_role = "BI Developer"
        monitor_task = "Track data freshness, failed refreshes, and reconciliation differences each reporting cycle."
        monitor_role = "BI Analyst"
    elif assessment.decision == CLASSICAL_ML:
        model_task = (
            f"Train a simple baseline for {name.lower()} and compare it with the current process on {requirement.success_measure.lower()}."
        )
        model_role = "Data Scientist"
        deploy_task = "Run predictions in shadow mode, expose confidence, and let the owning team review actions before automation."
        deploy_role = "ML Engineer"
        monitor_task = "Track outcome quality, input drift, subgroup performance, and a retraining or rollback trigger."
        monitor_role = "ML Engineer + Product Owner"
    elif assessment.decision == DEEP_LEARNING:
        model_task = (
            f"Train and compare a vision baseline for {name.lower()}; report defect-specific recall and false negatives on held-out photos."
        )
        model_role = "Computer Vision Engineer"
        deploy_task = "Integrate image scoring at inspection, with a human-review path for low-confidence or high-risk cases."
        deploy_role = "ML Engineer"
        monitor_task = "Review defect-specific misses and image-condition drift; sample production decisions for human audit."
        monitor_role = "Quality Lead + ML Engineer"
    else:  # Generative AI
        model_task = (
            f"Prototype a grounded generation workflow for {name.lower()} and evaluate factuality, omissions, and abstention on reviewed examples."
        )
        model_role = "GenAI Engineer"
        deploy_task = "Integrate the assistant with approved content, permission checks, citations, feedback, and a human escalation path."
        deploy_role = "Application Engineer"
        monitor_task = "Sample outputs for unsupported claims and omissions; track citation quality, user corrections, latency, and cost."
        monitor_role = "Product Owner + GenAI Engineer"

    data_task = f"Inventory {requirement.required_data.lower()} and verify permissions, coverage, and quality."
    if requirement.needs_learning_from_data:
        data_task += " Define labels and create a representative, leakage-safe evaluation split."
    elif assessment.decision == GENERATIVE_AI:
        data_task += " Record document versions and prepare representative questions with reviewed reference answers."

    return (
        LifecycleStage(
            stage="Problem framing",
            task=f"Agree the target user, baseline, and success threshold for {name.lower()}: {requirement.success_measure.lower()}.",
            role="Product Owner",
        ),
        LifecycleStage(stage="Data", task=data_task, role="Data Engineer + Data Owner"),
        LifecycleStage(stage="Model", task=model_task, role=model_role),
        LifecycleStage(stage="Deployment", task=deploy_task, role=deploy_role),
        LifecycleStage(stage="Monitoring", task=monitor_task, role=monitor_role),
    )


def write_report_csv(path: Path, assessments: Sequence[Assessment]) -> None:
    """Write one assessment row per requirement in UTF-8 CSV format."""

    path.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = (
        "key",
        "requirement",
        "decision",
        "reasons",
        "risks",
        "first_next_step",
    )
    with path.open("w", encoding="utf-8", newline="") as output:
        writer = csv.DictWriter(output, fieldnames=fieldnames)
        writer.writeheader()
        for assessment in assessments:
            requirement = assessment.requirement
            writer.writerow(
                {
                    "key": requirement.key,
                    "requirement": requirement.name,
                    "decision": assessment.decision,
                    "reasons": " ".join(assessment.reasons),
                    "risks": requirement.risks,
                    "first_next_step": requirement.first_next_step,
                }
            )


def write_lifecycle_markdown(path: Path, assessments: Sequence[Assessment]) -> None:
    """Write the stage, concrete task, and accountable role for each candidate."""

    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [
        "# AI Suitability Advisor: Lifecycle Map",
        "",
        "The map covers every non-rule-only recommendation, including Analytics/BI. "
        "Each stage has one concrete starter task and an accountable role.",
        "",
    ]
    for assessment in assessments:
        stages = build_lifecycle_map(assessment)
        if not stages:
            continue
        lines.extend(
            [
                f"## {assessment.requirement.key}: {assessment.requirement.name}",
                "",
                f"**Decision:** {assessment.decision}",
                "",
                "| Stage | Concrete task | Responsible role |",
                "| --- | --- | --- |",
            ]
        )
        for stage in stages:
            task = stage.task.replace("|", "\\|")
            lines.append(f"| {stage.stage} | {task} | {stage.role} |")
        lines.append("")
    path.write_text("\n".join(lines), encoding="utf-8")


def run_self_checks() -> None:
    """Small assert-based checks for the decision boundaries in this exercise."""

    by_key = {assessment.requirement.key: assessment for assessment in assess_all()}
    assert by_key["R1"].decision == NO_AI, "PAN format validation should use rules/code."
    assert by_key["R5"].decision == NO_AI, "GST calculation should use rules/code."
    assert by_key["R8"].decision == NO_AI, "Sorting invoices should use ordinary code."
    assert by_key["R4"].decision == DEEP_LEARNING, "Photo defect detection should use Deep Learning."
    assert by_key["R7"].decision == GENERATIVE_AI, "Policy question answering should use Generative AI."
    assert len(by_key["EXT-02"].reasons) >= 2, "A missing-data decision should explain readiness."


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        description="Assess business requirements and write a CSV report and lifecycle map."
    )
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent,
        help="Directory for generated files (default: this script's directory).",
    )
    parser.add_argument(
        "--self-test",
        action="store_true",
        help="Run the included assert-based decision checks before writing reports.",
    )
    args = parser.parse_args(argv)

    try:
        if args.self_test:
            run_self_checks()
            print("Self-checks passed (6 assertions).")
        assessments = assess_all()
        report_path = args.output_dir / "suitability_report.csv"
        lifecycle_path = args.output_dir / "lifecycle_map.md"
        write_report_csv(report_path, assessments)
        write_lifecycle_markdown(lifecycle_path, assessments)
    except (OSError, TypeError, ValueError) as error:
        print(f"Error: {error}", file=sys.stderr)
        return 1

    print(f"Assessed {len(assessments)} requirements:")
    for assessment in assessments:
        print(f"  {assessment.requirement.key}: {assessment.decision}")
    print(f"CSV report: {report_path}")
    print(f"Lifecycle map: {lifecycle_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
