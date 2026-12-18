"""Check the two archived E125 KL objectives against PyTorch distributions."""

from inspect import getclosurevars
from unittest.mock import patch

import numpy as np
import torch
from torch.distributions import Independent, Normal, kl_divergence

from validate import check_fusion, load_worker


def gaussian(mean, logvar):
    return Independent(Normal(mean, (0.5 * logvar).exp()), 1)


def check_sampled_kl(encoder):
    mean = torch.tensor([[-0.5, 0.8], [0.4, -0.2]], dtype=torch.float64)
    logvar = torch.tensor([[0.1, -1.7], [-0.3, 1.2]], dtype=torch.float64)
    noise = torch.tensor([[-0.2, 0.9], [1.5, 0.4]], dtype=torch.float64)
    with patch.object(torch, "randn_like", return_value=noise):
        latent, observed = encoder._sampled_objective(mean, logvar)
    posterior = gaussian(mean, logvar)
    expected_latent = mean + posterior.base_dist.scale * noise
    prior = gaussian(torch.zeros_like(mean), torch.zeros_like(logvar))
    expected = (posterior.log_prob(expected_latent) - prior.log_prob(expected_latent)).mean()
    torch.testing.assert_close(latent, expected_latent)
    torch.testing.assert_close(observed, expected)


def check_distillation_kl(encoder):
    checks = []

    def intercept_training(model, objective):
        if isinstance(model, encoder._PairedPima):
            return
        context = getclosurevars(objective).nonlocals
        student_mean, student_logvar = encoder._moments(model, context["acquired"])
        teacher = gaussian(context["teacher_mean"], context["teacher_logvar"])
        student = gaussian(student_mean, student_logvar)
        expected = kl_divergence(teacher, student).mean()
        torch.testing.assert_close(objective(), expected, atol=1e-6, rtol=1e-6)
        checks.append("teacher-to-student KL")

    rng = np.random.default_rng(18353)
    with patch.object(encoder, "_optimize", intercept_training):
        encoder.encode_pima(rng.normal(size=(20, 4)), rng.normal(size=(12, 13)), np.arange(12), 18353)
    assert checks == ["teacher-to-student KL"]


if __name__ == "__main__":
    torch.set_num_threads(1)
    encoder, _, _ = load_worker()
    check_fusion(encoder)
    check_sampled_kl(encoder)
    check_distillation_kl(encoder)
    print("PASS: product-of-experts, sampled posterior/prior KL term, and teacher-to-student KL")
