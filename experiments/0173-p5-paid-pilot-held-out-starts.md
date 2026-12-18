# Experiment 173: Can twelve paid observations identify which saved AFLOW campaigns should use structure?

- Experiment number: **173**
- Experiment key: `study:p5-paid-pilot-held-out-starts`
- Status: `science_complete`
- [Original report](../studies/p5-paid-pilot-held-out-starts/FINDINGS.md)
- Original report SHA-256: `63252a42a4ffb7fe8bce8f0276ca78f838b83104c3a08ab8b41d8f6474218b11`

The fixed paid-structure pilot model did not establish lower regret than the model using paid property information at either registered endpoint. On the 24 fresh AFLOW starts, terminal gain of the measured pilot over the matched property-input pilot was +1.66 meV/atom for repeat avoidance and −48.26 for the supervised forest. The corresponding adjusted intervals crossed zero. [Detailed results](../studies/p5-paid-pilot-held-out-starts/campaign.json) · [Independent analysis](../studies/p5-paid-pilot-held-out-starts/POST_RUN_REVIEW.md)

| Frozen continuation pair | Measured vs property pilot, 13–20 | Measured vs property pilot, 40 | Ideal terminal gain vs always-property, separately optimized |
| --- | ---: | ---: | ---: |
| Repeat avoidance | −20.63 [−131.53, 28.36] | +1.66 [−82.50, 90.81] | +107.88 |
| Supervised forest | −1.75 [−81.41, 52.67] | −48.26 [−191.34, 53.05] | +141.77 |

The repeat-avoidance structural pilot chose structure on 15 starts. It included all five starts with a practical terminal gain from always using the measured continuation, along with ten other starts. The forest pilot chose structure on 16 starts and missed three of the six practically favorable terminal starts. This distinguishes a missed opportunity from overuse of the policy. The property-input routing control may also select the measured continuation. The always-property path is the separate comparator that never uses structure in its later policy. [Committed decisions](../studies/p5-paid-pilot-held-out-starts/campaign_pilot_commitment.json)

The four pilot versions share the same six-feature ridge model, fixed fitting penalty and routing rule. The worker trained using recorded original starting memberships, sliced every input to its 12 paid observations, and wrote and checked the complete new-start decisions before opening either fresh continuation. These later campaign outcomes were already public as aggregate results when this study was designed. The same 24 fresh memberships and 1,036 calculated recipe outcomes support both policy comparisons, so the test estimates within-source transfer to different initial sets. No new outcome or policy path was generated. [Registration](../studies/p5-paid-pilot-held-out-starts/registration.json) · [Locust receipt](../studies/p5-paid-pilot-held-out-starts/execution_receipt.json) · [Pilot worker](../studies/p5-paid-pilot-held-out-starts/pilot_transfer.py)

The next report traces the recorded gain across broader assay windows. That distinguishes where a possible late advantage appears from early changes that could have informed the pilot. [Experiment 172](https://github.com/jonmui28/P5/blob/main/experiments/0172-p5-switch-opportunity-activation-quota.md)
