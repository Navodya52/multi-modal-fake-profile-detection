"""Tiny invented examples only: no research records or reserved observations."""
import pytest
from preprocessing.conversation import behavioral_features, norm, parse
from preprocessing.split_validation import require_disjoint, require_training_subset


def test_pipe_speakers_are_canonicalized():
    assert parse('UserA: hello | UserB: hello back') == [('A', 'hello'), ('B', 'hello back')]


def test_first_speaker_preserves_original_order():
    assert parse('Person B: first | Person A: next') == [('A', 'first'), ('B', 'next')]


def test_inline_format_matches_original_parser():
    assert parse('Alpha: hello Beta: welcome Alpha: thanks') == [('A', 'hello'), ('B', 'welcome'), ('A', 'thanks')]


@pytest.mark.parametrize('text', ['', 'hello', 'A: only one', 'A: first | B:', 'A: first | B: second | C: third', 'A: first | malformed'])
def test_invalid_conversations_are_rejected(text):
    with pytest.raises(ValueError):
        parse(text)


def test_historical_parser_does_not_impose_alternation():
    assert parse('A: first | A: second | B: third') == [('A', 'first'), ('A', 'second'), ('B', 'third')]


def test_normalization_uses_original_word_character_rule():
    assert norm(' Hi,  THERE!! 42 ') == 'hi there 42'


def test_behavioral_feature_values_and_schema():
    result = behavioral_features('A: money urgent! | B: trust love?')
    assert len(result) == 21
    assert result['message_count'] == 2
    assert result['avg_message_length_chars'] == 12
    assert result['character_count'] == 25
    assert result['word_count'] == 4
    assert result['question_count'] == result['exclamation_count'] == 1
    assert result['financial_count'] == result['urgency_count'] == result['trust_count'] == result['romantic_count'] == 1
    assert result['has_investment'] == 0


def test_lexicons_are_case_insensitive_and_word_bounded():
    result = behavioral_features('A: LOVE crypto investment bank transfer | B: lovely thankful')
    assert result['romantic_count'] == 1  # lovely must not match love
    assert result['investment_count'] == 2
    assert result['financial_count'] == 2
    assert result['trust_count'] == 0


def test_urls_and_multiword_features_keep_original_counting():
    result = behavioral_features('A: www.example.invalid video call | B: miss you right now https://example.invalid')
    assert result['url_count'] == 2
    assert result['verification_count'] == result['romantic_count'] == result['urgency_count'] == 1


def test_known_group_separation_allows_multiple_rows_within_same_group():
    assert require_disjoint({'train': [{'id': 'toy-a', 'group_id': 'group-a'}, {'id': 'toy-b', 'group_id': 'group-a'}],
                             'validation': [{'id': 'toy-c', 'group_id': 'group-b'}]})


@pytest.mark.parametrize('key', ['id', 'group_id'])
def test_cross_partition_overlap_rejected(key):
    left = {'id': 'toy-a', 'group_id': 'group-a'}
    right = {'id': 'toy-b', 'group_id': 'group-b'}
    right[key] = left[key]
    with pytest.raises(ValueError, match='overlap'):
        require_disjoint({'train': [left], 'validation': [right]})


def test_missing_group_rejected():
    with pytest.raises(ValueError, match='missing'):
        require_disjoint({'train': [{'id': 'toy-a', 'group_id': ''}]})


def test_balanced_subset_must_be_training_only():
    assert require_training_subset([{'id': 'toy-a'}, {'id': 'toy-b'}], [{'id': 'toy-a'}])
    with pytest.raises(ValueError, match='non-training'):
        require_training_subset([{'id': 'toy-a'}], [{'id': 'toy-new'}])
