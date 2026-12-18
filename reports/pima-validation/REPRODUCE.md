# Reproduce the PIMA validation

From the root of a P5 checkout, copy the four scripts to a scratch directory. The scripts use the archived input from Experiment 108 and load the unchanged encoder and acquisition code from Experiment 125. The only publication change to the harness is the option to supply the archives path explicitly. The original validation ran with CPU PyTorch 2.8.0 and used NumPy, SciPy, and scikit-learn.

```powershell
$source = Join-Path (Get-Location) 'reports/pima-validation'
$env:P5_PIMA_ARCHIVES = (Resolve-Path 'artifacts').Path
$scratch = Join-Path ([IO.Path]::GetTempPath()) ('p5-pima-' + [guid]::NewGuid())
New-Item -ItemType Directory -Path $scratch | Out-Null
foreach ($file in @('validate.py', 'check_formulas.py', 'pairing_sensitivity.py', 'check_results.py')) {
    Copy-Item -LiteralPath (Join-Path $source $file) -Destination $scratch
}
$index = 'https://raw.githubusercontent.com/CederGroupHub/alab_gpss_public/1be61e7751553d6725d9bd1825dabf7ced186101/data/dataset.json'
Invoke-WebRequest -Uri $index -OutFile (Join-Path $scratch 'gpss_dataset.json')
$env:OPENBLAS_NUM_THREADS = '1'
$env:MKL_NUM_THREADS = '1'
python -B (Join-Path $scratch 'check_formulas.py')
python -B (Join-Path $scratch 'validate.py')
python -B (Join-Path $scratch 'pairing_sensitivity.py')
python -B (Join-Path $scratch 'check_results.py')
```

The runner validates the pinned assay-index checksum and joins it to the archived rows by site ID. It prints the summary and writes per-fit and per-start outputs under `$scratch`. The released [campaign results](results.json) record the encoder archive and raw payload checksums. [Experiment 108 data provenance](../../studies/p5-gpss-long-horizon-xrd-replay/DATA_PROVENANCE.md) · [Experiment 125](../../experiments/0125-p5-frozen-property-free-pima.md)
