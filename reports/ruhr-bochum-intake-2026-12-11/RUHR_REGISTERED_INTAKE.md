# Ruhr Bochum measured-library intake

RUB **10669** provides 342 physically registered sites with energy-dispersive X-ray composition, integrated XRD spectra, and room-temperature four-point-probe resistance and resistivity readings. Its 342 diffraction curves share a 6,953-point angle grid. The registered spectra and normalized metal fractions give P5 a larger candidate pool for a follow-up. The resistance endpoint still needs a reviewed rule for handling repeat readings and measurement signs. [MDI Sample 10669](https://db.mdi.ruhr-uni-bochum.de/object/241106-k3-1-106937) · [Marx et al. data release](https://doi.org/10.5281/zenodo.15754300) · [Measurement methods](https://arxiv.org/pdf/2509.12946)

## Physical registration

For every one of the 342 spectrum IDs in Sample 10669, the intake read that ID’s first raw Bruker frame header from the Zenodo ZIP using bounded HTTP byte ranges. The first two `AXES2` coordinates identify the stage position in millimetres. They agreed with the phase overview and resistance coordinate to within 1e-6 mm at every site. The observed mapping is measurement area = filename index + 1. The MDI and Zenodo integrated exports match by spectrum filename, uncompressed member size and CRC at all sites. The two repositories’ site-level source lineage links the integrated file to that raw frame name.

The release’s metal-normalized composition and resistance tables match on all 342 published coordinates. The raw EDX export contains 420 grid points. Under the documented instrument axes the selected sites have unique nearest raw EDX points, at most 0.032 mm away with a minimum second-nearest distance of 4.470 mm. This agrees with the 342 imported measurement areas described by the MDI data model. [MDI data management plan](https://db.mdi.ruhr-uni-bochum.de/rubric/publication)

RUB **10408** also has composition, a position-indexed XRD phase table and resistance for the same 342 sites. The site check for this specimen covers XRD-derived phase labels. The full coordinate check for its raw frames requires a remaining archive access or integration step. [MDI Sample 10408](https://db.mdi.ruhr-uni-bochum.de/object/240619-k5-1-77661)

## Endpoint readiness

Sample 10669 includes 30 readings per site, with complete timestamps and finite resistance and resistivity values. The Zenodo and MDI records agree on the 10,260 coordinates, timestamps and reported resistance values. The publication derives resistivity from the four-point-probe resistance and film thickness. Its per-reading resistivity column is positive throughout at 248 sites, mixed in sign at 87, and negative throughout at seven. A replay needs a fixed aggregation and quality rule with a physically meaningful endpoint before fitting or computing regret. The intake did no optimization. [Marx et al. methods and data](https://arxiv.org/pdf/2509.12946) · [Zenodo release](https://doi.org/10.5281/zenodo.15754300)

- [Per-site diffraction frame and coordinate receipts](RUHR_SITE_REGISTRATION_FINAL.json)
- [Spectra and raw resistance quality checks](RUHR_MEASUREMENT_QA.json)
- [Published composition and resistivity table checks](RUHR_PUBLISHED_TABLES.json)
