"""Constructed scalar/vector fixtures; no models or saved predictions."""
import importlib.util
import pytest
from evaluation.validation import confusion_counts, threshold_labels
from explainability.text import coefficient_table, word_removal_deltas, word_removal_variants


def test_threshold_boundary_is_positive_in_frozen_protocol():
    assert threshold_labels([0, 0.499999, 0.5, 1]) == [0, 0, 1, 1]


@pytest.mark.parametrize('value', [-0.1, 1.1, float('nan'), float('inf'), -float('inf')])
def test_invalid_probabilities_rejected(value):
    with pytest.raises(ValueError):
        threshold_labels([value])


def test_threshold_tuning_not_silently_enabled():
    with pytest.raises(ValueError, match='0.5'):
        threshold_labels([0.2], threshold=0.2)


def test_confusion_order_is_true_label_then_prediction():
    assert confusion_counts([0, 0, 1, 1], [0, 1, 0, 1]) == [[1, 1], [1, 1]]
    assert confusion_counts([0, 0, 1], [0, 1, 1]) == [[1, 1], [0, 1]]


@pytest.mark.parametrize('labels,predictions', [([], []), ([0], []), ([0, 2], [0, 1])])
def test_invalid_label_alignment_rejected(labels, predictions):
    with pytest.raises(ValueError):
        confusion_counts(labels, predictions)


def test_global_coefficients_have_preserved_sign_and_order():
    rows = coefficient_table(['toy-negative', 'toy-positive', 'toy-neutral'], [-2, 3, 0])
    assert [row['coefficient'] for row in rows] == [-2, 0, 3]
    assert rows[0]['feature'] == 'toy-negative'
    with pytest.raises(ValueError):
        coefficient_table(['toy-a'], [])


def test_word_removal_is_position_based_and_preserves_duplicates():
    words, variants = word_removal_variants('echo echo last')
    assert words == ['echo', 'echo', 'last']
    assert variants == ['echo last', 'echo last', 'echo echo']


def test_word_removal_preserves_historical_40_word_asymmetry():
    words, variants = word_removal_variants(' '.join(f'toy{i}' for i in range(45)))
    assert len(words) == len(variants) == 40
    assert len(variants[0].split()) == 39
    assert 'toy40' not in variants[0]


def test_empty_word_removal_has_no_variants():
    assert word_removal_variants('  ') == ([], [])


def test_score_delta_preserves_sign():
    assert word_removal_deltas(0.75, [0.5, 1.0]) == [0.25, -0.25]


@pytest.mark.skipif(importlib.util.find_spec('sklearn') is None or importlib.util.find_spec('numpy') is None,
                    reason='numpy/scikit-learn unavailable; recorded ML environment not installed')
def test_original_sklearn_metrics_on_invented_fixture():
    from evaluation.classification import classification_metrics
    result = classification_metrics([0, 0, 1, 1], [0.1, 0.8, 0.9, 0.2])
    assert result['accuracy'] == result['macro_f1'] == 0.5
    assert result['confusion'] == [[1, 1], [1, 1]]


@pytest.mark.skipif(importlib.util.find_spec('tensorflow') is None, reason='TensorFlow unavailable; model construction not tested')
def test_original_cnn_architecture_with_random_initialization_only():
    from preprocessing.image import cnn
    model = cnn(True)
    assert model.input_shape == (None, 128, 128, 3)
    assert model.output_shape == (None, 1)
