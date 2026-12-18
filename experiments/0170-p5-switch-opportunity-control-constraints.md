# Experiment 170: Which matched controls constrain the apparent hindsight opportunity?

- Experiment number: **170**
- Experiment key: `study:p5-switch-opportunity-control-constraints`
- Status: `science_complete`
- [Original report](../studies/p5-switch-opportunity-control-constraints/FINDINGS.md)
- Original report SHA-256: `8c5e6bbf98ddf7f957765704ba0f27325a5f6483072e340b388d4f8f58e70c37`

Removing a single target comparator restored a practical hindsight opportunity in only three of the 84 case-window comparisons. Each was on AFLOW. Dropping the matched property-only target restored two cases. Dropping the structural reassignment target restored one. Dropping the nominal target, the ordinary-EI target, or every companion-window harm guard restored none. [Detailed bounds](../studies/p5-switch-opportunity-control-constraints/campaign.json) · [Independent review](../studies/p5-switch-opportunity-control-constraints/POST_RUN_REVIEW.md)

| Case | Window | Target comparison omitted | Full-control feasible gain | Relaxed feasible gain |
| --- | --- | --- | ---: | ---: |
| E165 full AFLOW, fresh starts | 13–20 | Matched property-only | 10.07 | 20.28 |
| E153 full AFLOW | 13–20 | Reassigned structure | 16.55 | 22.24 |
| E160 full AFLOW | 40 | Matched property-only | 12.48 | 35.87 |

Values are in meV/atom. Each omission changes only the indicated target constraint. All arms keep the same saved paths, identified starts, and ordinary-EI fallback. The shared binary selection still applies to the remaining targets and to the registered companion harm guards. Some omissions materially enlarged ceilings in cases already above the practical threshold. The table lists only transitions from a certified sub-threshold full comparison to a verified feasible gain of at least 20. [Registration](../studies/p5-switch-opportunity-control-constraints/registration.json) · [Archived code](../studies/p5-switch-opportunity-control-constraints/ceiling_extensions.py)

The pattern identifies the matched property-only control and the reassignment contrast as consequential for a small set of reported opportunities. Dropping controls did not extend those opportunities to a separate archive family. The next analysis checks threshold sensitivity directly. [Locust receipt](../studies/p5-switch-opportunity-control-constraints/execution_receipt.json)
