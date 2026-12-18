#!/bin/bash
#SBATCH --job-name=p5-e173
#SBATCH --partition=ntrask
#SBATCH --account=ntrask
#SBATCH --qos=normal
#SBATCH --cpus-per-task=1
#SBATCH --mem=2G
#SBATCH --time=00:10:00
#SBATCH --output=campaign-%j.log
set -euo pipefail
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 MKL_NUM_THREADS=1
test ! -e campaign.json
sha256sum -c launch_sha256.txt
"$HOME/miniconda3/bin/python" -B -m zipfile -e input_tapes.zip inputs
mkdir work-output
"$HOME/miniconda3/bin/python" -B pilot_transfer.py pilot_inputs.json work-output/campaign.json
mv work-output/campaign.json campaign.json
sha256sum campaign.json
mv work-output/campaign_pilot_commitment.json campaign_pilot_commitment.json
sha256sum campaign_pilot_commitment.json
