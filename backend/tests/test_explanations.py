import numpy as np
from ml.explain import kernel_shap


def test_shap_linear():
    rng = np.random.default_rng(7)
    background = rng.normal(size=(30, 20))
    point = rng.normal(size=20)
    weights = rng.normal(size=20)
    values = kernel_shap(lambda x: x @ weights, point, background, 150)
    np.testing.assert_allclose(values, (point - background.mean(axis=0)) * weights, atol=1e-7)


def test_shap_interaction():
    def score(x):
        return x[:, 0] * x[:, 1]

    values = kernel_shap(score, np.ones(20), np.zeros((30, 20)), 150)
    np.testing.assert_allclose(values[:2], 0.5, atol=1e-7)
    np.testing.assert_allclose(values[2:], 0, atol=1e-7)
