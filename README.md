# AI Suitability Advisor for Business Requirements

A small, standard-library Python program that helps a delivery manager choose a sensible first solution for a business request. It recommends one of five categories, explains its choice, records risks and a first next step, and writes a five-stage lifecycle map for each non-rule-only recommendation.

## Files

- `ai_suitability_advisor.py` — requirements data, decision function, lifecycle map, report writers, and optional assert-based self-checks.
- `suitability_report.csv` — generated report with one row per requirement.
- `lifecycle_map.md` — generated project stages, concrete starter tasks, and accountable roles.

The two additional examples created for this exercise are `EXT-01` (monthly sales trends by region) and `EXT-02` (support ticket routing). The second example deliberately marks its labeled data as unavailable to show that a model recommendation is not approval to build or deploy it.

## Categories and decision logic

- **AI** is the broad field of systems that perform tasks involving perception, prediction, reasoning, or language.
- **Machine Learning (ML)** is a part of AI: it learns patterns from examples rather than relying only on hand-written rules.
- **Deep Learning** is ML based on multi-layer neural networks. It is a common fit for complex inputs such as images.
- **Generative AI** creates or transforms content such as text. Retrieval-augmented generation (RAG) can ground an answer in approved documents, but the result still needs evaluation, access control, and a way to abstain or escalate.
- **Analytics/BI** aggregates and explores business data. It can be valuable without using AI or training a model.

The decision function follows a simple order: use rules/code if fixed rules fully meet the need; otherwise recommend Generative AI for content generation, Deep Learning for image input, Classical ML for a learned prediction or classification, and Analytics/BI for aggregate or trend analysis. An unspecified case falls back to ordinary code. Data availability is reported as a readiness condition; it does not silently change the category.

This is a first-pass advisor, not an automatic approval. Teams should confirm problem value, data rights and quality, a baseline, acceptance metrics, human review needs, and operational ownership before building.

## Run

Python 3.10 or later is recommended. No third-party packages are required.

From this directory:

```bash
python3 ai_suitability_advisor.py
```

The script writes or refreshes `suitability_report.csv` and `lifecycle_map.md` beside itself. To write the files elsewhere:

```bash
python3 ai_suitability_advisor.py --output-dir ./submission-output
```

Run the included assert-based checks as part of execution with:

```bash
python3 ai_suitability_advisor.py --self-test
```

The checks cover PAN validation, GST calculation, invoice sorting, photo defect detection, HR policy Q&A, and the missing-data explanation.

## Sample output

```text
Assessed 10 requirements:
  R1: No AI (rules/code)
  R2: Classical ML
  R3: Generative AI
  R4: Deep Learning
  R5: No AI (rules/code)
  R6: Classical ML
  R7: Generative AI
  R8: No AI (rules/code)
  EXT-01: Analytics/BI
  EXT-02: Classical ML
CSV report: /path/to/day2_task/suitability_report.csv
Lifecycle map: /path/to/day2_task/lifecycle_map.md
```

Example report rows (reasons are shortened here for readability):

| Key | Requirement | Decision | First next step |
| --- | --- | --- | --- |
| R1 | Validate PAN number format | No AI (rules/code) | Confirm the accepted format and distinguish syntax checks from issuer verification. |
| R4 | Detect defects in product photos | Deep Learning | Agree on a defect taxonomy and sample images across products, shifts, and camera conditions. |
| R7 | Answer employee questions from the HR policy PDF | Generative AI | Inventory approved policy versions and define access rules, citations, and escalation topics. |
| EXT-02 | Route incoming support tickets to the right team | Classical ML | Export a permissioned ticket sample and label a representative set with the receiving teams. |

## Lifecycle covered

Every Analytics/BI, Classical ML, Deep Learning, and Generative AI recommendation gets these five stages in `lifecycle_map.md`:

1. Problem framing
2. Data
3. Model or analytics implementation
4. Deployment
5. Monitoring

The map assigns a responsible role to each task, such as Product Owner, Data Engineer, Data Scientist, BI Developer, ML Engineer, or GenAI Engineer. Rule-only recommendations do not get a model lifecycle; their report row still gives a practical next step and risk to check.
