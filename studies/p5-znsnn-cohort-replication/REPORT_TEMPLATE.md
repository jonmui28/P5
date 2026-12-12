# Experiment 79 findings

{overview}

![Wafer-level final-regret effects and frozen predictor errors](e79_results.png)

| Policy | Mean final regret (eV) |
|---|---:|
{policy_rows}

Intact XRD had lower wafer-mean regret against both controls on {wafers_better_against_both} of 22 wafers. Composition EI reached the recorded optimum on {zero_baseline_count} of 88 starts, leaving zero opportunity for improvement on those starts.

## Frozen condition predictor

| Model | Mean absolute error of the final-regret effect (eV) |
|---|---:|
{predictor_rows}

The original E74 predictors used the first six acquired property and XRD pairs on one predetermined start per wafer. They predict intact-minus-composition final regret and have no feedback into the optimizer. The nested score uses points from that fixed initial set. [Frozen coefficients](E74_FROZEN_PREDICTOR.json) · [Experiment 74](../../experiments/0074-p5-xrd-dataset-conditions.md) · [Wafer forecasts and errors](result/evidence/frozen_predictor_evaluation.json)

## Wafer results

Within each start the foil averages eight fixed local shuffles. The four matched starts then contribute equally to each wafer result. All 22 source-qualified 44-site wafers receive equal weight. They share a provider, and apparatus, time and sample preparation may confound associations. The archive supplies the Zn/Sn cation fractions used as candidate inputs. [Source qualification](SOURCE_QUALIFICATION.md) · [Reviewed design](DESIGN.md) · [Independent review](POST_RUN_REVIEW.md)

| HTEM library | Intact minus composition (eV) | Intact minus mean local shuffle (eV) |
|---|---:|---:|
{wafer_rows}

Locust job `{job_id}` completed the retrospective replays. Best-observed simple regret after 20 property measurements is the sole BO performance endpoint. [Evidence archive](../../artifacts/p5-experiment-0079-znsnn-cohort-replication.zip)
