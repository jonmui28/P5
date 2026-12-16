# Experiment 128: Does XRD identify productive local composition neighborhoods?

- Experiment number: **128**
- Experiment key: `study:p5-xrd-local-search-screen`
- Status: `science_complete`
- [Original report](../studies/p5-xrd-local-search-screen/FINDINGS.md)
- Original report SHA-256: `b8a27c53986ca48869206c63cbf8acc14843d939a10e52e09f68fbe43a40408b`


The screen found a favorable pattern in Ba–Cu–S and no improvement in Cr–Mn–O. Neither archive met the registered advancement rule. This was a retrospective screen with access to both neighbors' own archived XRD. No optimization campaign was triggered.

## Relation to CAMEO

CAMEO's published implementation learns a phase map, then uses phase-specific property GPs and phase-region selection to direct optimization. The proposed P5 policy would retain one contextual recipe GP, use overlapping recipe neighborhoods around strong measured samples, and let acquired XRD influence the allocation of assays between them. The broad motivation is shared with CAMEO. The specific experiment asks for the incremental value of XRD against the same local-search policy using composition and property. [Kusne et al., CAMEO paper](https://tsapps.nist.gov/publication/get_pdf.cfm?pub_id=929196)

## Method and results

The two fixed-process development archives supplied three 44-site wafers per chemistry. A high property exceeded the 75th percentile of the assays on the other two wafers of its chemistry. For every covered high-property anchor, the same-wafer candidate pairs were matched by composition distance and direction. A pair's closer recipe was the geometric reference. The XRD rule chose the spectrum most similar to the anchor. Two geometry-based, one-to-one reassignments of scans per wafer tested pairing sensitivity while retaining the matches and assays. The high-property hit rates average pairs within anchors, anchors within wafers, then covered wafers equally.

| Material and wafer | Covered high anchors | Matched pairs | Recipe distance | Intact XRD | Mean reassigned XRD |
| --- | ---: | ---: | ---: | ---: | ---: |
| Cr–Mn–O 6837 | 16 | 77 | 32.3% | 30.1% | 32.9% |
| Cr–Mn–O 6959 | 1 | 4 | 0.0% | 0.0% | 0.0% |
| Cr–Mn–O 7213 | 16 | 65 | 52.7% | 51.7% | 50.7% |
| **Cr–Mn–O, covered-wafer mean** | **2 wafers** | **142** | **42.5%** | **40.9%** | **41.8%** |
| Ba–Cu–S 10037 | 3 | 15 | 0.0% | 6.7% | 5.7% |
| Ba–Cu–S 10038 | 6 | 29 | 29.0% | 43.2% | 25.6% |
| Ba–Cu–S 10044 | 43 | 212 | 99.1% | 99.1% | 98.2% |
| **Ba–Cu–S, covered-wafer mean** | **3 wafers** | **256** | **42.7%** | **49.7%** | **43.2%** |

In Ba–Cu–S, intact XRD beat both comparators on two wafers. On wafer 10044, 43/44 sites exceeded the threshold and the recipe hit rate was already 99.1%. This wafer remains in the registered average. Ba's overall gain was 6.9 percentage points over recipe distance and 6.5 over reassigned XRD. The recipe gain fell short of the registered 10-point margin. Cr had lower hit rates with intact spectra than with either reference. Cr wafer 6959 had one qualifying anchor and is excluded from the covered-wafer mean. An eligible measured high anchor was present in 22/24 counted Cr starts and 24/24 Ba starts.

Perturbing the scan assignments changed an average of 45.5% of spectral choices on covered Cr wafers and 41.6% on covered Ba wafers. The six wafers share an archival source lineage, and overlapping pairs contribute within-wafer evidence. The observed association supplies no estimate of campaign regret with unmeasured spectra hidden.

Locust job 192768 produced both measured screens. The analysis reports the wafer-level effects and the registered advance decision.
