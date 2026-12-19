# E191 Locust quota failure

Locust job 193468 exited with code 1 after the home filesystem reported `Disk quota exceeded` during a campaign-journal `fsync`. The worker never wrote a complete campaign result. The journal and batch log were recovered with their original Locust checksums.

The journal preserved 6,386 counted archive observations, 159 complete paths and 31 of the 48 matched panels. Independent selection replay passed on 159 complete paths. The registered full-block efficacy analysis remains unavailable. No additional experiment was submitted.

[Journal audit](quota-failure-audit.json) · [Original journal and job log](../../artifacts/p5-experiment-0191-locust-quota-evidence.zip)
