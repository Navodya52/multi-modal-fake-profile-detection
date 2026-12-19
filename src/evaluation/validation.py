"""Dependency-free binary threshold/count checks, not new model evaluation."""
import math

def threshold_labels(probabilities, threshold=0.5):
    if threshold != 0.5:
        raise ValueError('Frozen protocol requires threshold 0.5')
    values = list(probabilities)
    if any(not math.isfinite(x) or x < 0 or x > 1 for x in values):
        raise ValueError('Probabilities must be finite and in [0, 1]')
    return [int(x >= threshold) for x in values]

def confusion_counts(labels, predictions):
    labels, predictions = list(labels), list(predictions)
    if not labels or len(labels) != len(predictions):
        raise ValueError('Nonempty aligned labels required')
    if any(x not in (0, 1) for x in labels + predictions):
        raise ValueError('Binary labels 0/1 required')
    return [[sum(y == i and p == j for y, p in zip(labels, predictions))
             for j in (0, 1)] for i in (0, 1)]
