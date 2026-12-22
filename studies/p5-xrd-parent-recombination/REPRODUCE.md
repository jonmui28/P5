# Reproduce Experiment 210

Use Python 3.11 with NumPy, SciPy and Matplotlib. This replay used Python from the factory environment with NumPy 2.4.6 and SciPy 1.17.1. Work in the extracted E210 archive directory containing `replay210.py`. For `E118_SOURCE`, extract the E118 archive's `studies/p5-jarvis-formation-energy-xrd` directory. It provides the exact `public.npz`, `evaluator.npz`, `DATA_RECEIPT.json`, and `registration.json`. The E210 files already include the accepted plan review and frozen starts. Run under a new output directory copy to retain the original outputs.

```text
python -B test210.py
python -B replay210.py qualify --source E118_SOURCE --jobs 4
python -B replay210.py run --source E118_SOURCE --jobs 6
python -B analyze210.py --source E118_SOURCE
```

The code reuses verbatim E118 diffraction preprocessing and E202 property-only forest routines. E210 adapts the latter to nominal JARVIS descriptors and exposes full acquisition orders for auditing. Spectra and targets from the evaluator are revealed incrementally to each simulated policy. No experimental or property inputs need to be generated. The ZIP contains the 96 compressed panel tapes and source for rerunning the numerical checks. The development and evaluation start sets are saved in the registration.

[Experiment 118 archive](../../artifacts/p5-experiment-0118-p5-jarvis-formation-energy-xrd.zip) · [Design](DESIGN.md) · [Published results](FINDINGS.md)
