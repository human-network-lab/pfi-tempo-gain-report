"""The two properties the report rests on, checked on a synthetic circle."""

import numpy as np

from pfi_tempo_gain import accuracy, tempo

T = np.linspace(0, 2 * np.pi, 500, endpoint=False)
TARGET = np.column_stack([np.cos(T), np.sin(T)])


def test_scaled_trace_has_gain_and_no_scale_free_error():
    g = 1.2
    x, y = g * TARGET[:, 0], g * TARGET[:, 1]
    m = accuracy.accuracy_metrics(x, y, TARGET)
    assert np.isclose(m["gain"], g, atol=1e-3)
    assert np.isclose(m["mpe"], g - 1, atol=1e-3)  # every point 0.2 off the circle
    assert m["mpe_scalefree"] < 1e-3


def test_trace_on_the_target_has_no_error():
    m = accuracy.accuracy_metrics(TARGET[:, 0], TARGET[:, 1], TARGET)
    assert m["mpe"] < 1e-4 and np.isclose(m["gain"], 1, atol=1e-3)


def test_dominant_frequency():
    fps = 72.0
    t = np.arange(int(90 * fps)) / fps
    assert np.isclose(tempo.dominant_freq(np.sin(2 * np.pi * 0.3 * t), fps), 0.3, atol=0.005)
