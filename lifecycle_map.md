# AI Suitability Advisor: Lifecycle Map

The map covers every non-rule-only recommendation, including Analytics/BI. Each stage has one concrete starter task and an accountable role.

## R2: Predict which customers will cancel next month

**Decision:** Classical ML

| Stage | Concrete task | Responsible role |
| --- | --- | --- |
| Problem framing | Agree the target user, baseline, and success threshold for predict which customers will cancel next month: recall and precision in the top-risk group, measured on a later time period. | Product Owner |
| Data | Inventory historical customer features and cancellation outcomes with dates and verify permissions, coverage, and quality. Define labels and create a representative, leakage-safe evaluation split. | Data Engineer + Data Owner |
| Model | Train a simple baseline for predict which customers will cancel next month and compare it with the current process on recall and precision in the top-risk group, measured on a later time period. | Data Scientist |
| Deployment | Run predictions in shadow mode, expose confidence, and let the owning team review actions before automation. | ML Engineer |
| Monitoring | Track outcome quality, input drift, subgroup performance, and a retraining or rollback trigger. | ML Engineer + Product Owner |

## R3: Summarise long support emails

**Decision:** Generative AI

| Stage | Concrete task | Responsible role |
| --- | --- | --- |
| Problem framing | Agree the target user, baseline, and success threshold for summarise long support emails: useful summaries with no material omission or invented commitments. | Product Owner |
| Data | Inventory a permissioned, redacted sample of support emails and human-written summaries and verify permissions, coverage, and quality. Record document versions and prepare representative questions with reviewed reference answers. | Data Engineer + Data Owner |
| Model | Prototype a grounded generation workflow for summarise long support emails and evaluate factuality, omissions, and abstention on reviewed examples. | GenAI Engineer |
| Deployment | Integrate the assistant with approved content, permission checks, citations, feedback, and a human escalation path. | Application Engineer |
| Monitoring | Sample outputs for unsupported claims and omissions; track citation quality, user corrections, latency, and cost. | Product Owner + GenAI Engineer |

## R4: Detect defects in product photos

**Decision:** Deep Learning

| Stage | Concrete task | Responsible role |
| --- | --- | --- |
| Problem framing | Agree the target user, baseline, and success threshold for detect defects in product photos: defect-specific recall and false-negative rate on unseen production photos. | Product Owner |
| Data | Inventory representative product photos labeled by defect type and acceptable condition and verify permissions, coverage, and quality. Define labels and create a representative, leakage-safe evaluation split. | Data Engineer + Data Owner |
| Model | Train and compare a vision baseline for detect defects in product photos; report defect-specific recall and false negatives on held-out photos. | Computer Vision Engineer |
| Deployment | Integrate image scoring at inspection, with a human-review path for low-confidence or high-risk cases. | ML Engineer |
| Monitoring | Review defect-specific misses and image-condition drift; sample production decisions for human audit. | Quality Lead + ML Engineer |

## R6: Forecast weekly product demand

**Decision:** Classical ML

| Stage | Concrete task | Responsible role |
| --- | --- | --- |
| Problem framing | Agree the target user, baseline, and success threshold for forecast weekly product demand: forecast error by product and horizon against a seasonal-naive baseline. | Product Owner |
| Data | Inventory dated product sales, stock-outs, promotions, and relevant calendar effects and verify permissions, coverage, and quality. Define labels and create a representative, leakage-safe evaluation split. | Data Engineer + Data Owner |
| Model | Train a simple baseline for forecast weekly product demand and compare it with the current process on forecast error by product and horizon against a seasonal-naive baseline. | Data Scientist |
| Deployment | Run predictions in shadow mode, expose confidence, and let the owning team review actions before automation. | ML Engineer |
| Monitoring | Track outcome quality, input drift, subgroup performance, and a retraining or rollback trigger. | ML Engineer + Product Owner |

## R7: Answer employee questions from the HR policy PDF

**Decision:** Generative AI

| Stage | Concrete task | Responsible role |
| --- | --- | --- |
| Problem framing | Agree the target user, baseline, and success threshold for answer employee questions from the hr policy pdf: answers are supported by correct policy passages and abstain when evidence is missing. | Product Owner |
| Data | Inventory current, approved hr policy pdfs with version, owner, and access metadata and verify permissions, coverage, and quality. Record document versions and prepare representative questions with reviewed reference answers. | Data Engineer + Data Owner |
| Model | Prototype a grounded generation workflow for answer employee questions from the hr policy pdf and evaluate factuality, omissions, and abstention on reviewed examples. | GenAI Engineer |
| Deployment | Integrate the assistant with approved content, permission checks, citations, feedback, and a human escalation path. | Application Engineer |
| Monitoring | Sample outputs for unsupported claims and omissions; track citation quality, user corrections, latency, and cost. | Product Owner + GenAI Engineer |

## EXT-01: Show monthly sales trends by region

**Decision:** Analytics/BI

| Stage | Concrete task | Responsible role |
| --- | --- | --- |
| Problem framing | Agree the target user, baseline, and success threshold for show monthly sales trends by region: reconciled monthly totals with clear filters and refresh dates. | Product Owner |
| Data | Inventory dated sales transactions with consistent product and region dimensions and verify permissions, coverage, and quality. | Data Engineer + Data Owner |
| Model | Build a SQL aggregation and dashboard for show monthly sales trends by region, then reconcile totals against source records. | Analytics Engineer |
| Deployment | Publish the dashboard with agreed filters, access controls, and a documented refresh schedule. | BI Developer |
| Monitoring | Track data freshness, failed refreshes, and reconciliation differences each reporting cycle. | BI Analyst |

## EXT-02: Route incoming support tickets to the right team

**Decision:** Classical ML

| Stage | Concrete task | Responsible role |
| --- | --- | --- |
| Problem framing | Agree the target user, baseline, and success threshold for route incoming support tickets to the right team: top-team accuracy and routing time, compared with current manual triage. | Product Owner |
| Data | Inventory historical ticket text paired with the team that resolved each ticket and verify permissions, coverage, and quality. Define labels and create a representative, leakage-safe evaluation split. | Data Engineer + Data Owner |
| Model | Train a simple baseline for route incoming support tickets to the right team and compare it with the current process on top-team accuracy and routing time, compared with current manual triage. | Data Scientist |
| Deployment | Run predictions in shadow mode, expose confidence, and let the owning team review actions before automation. | ML Engineer |
| Monitoring | Track outcome quality, input drift, subgroup performance, and a retraining or rollback trigger. | ML Engineer + Product Owner |
