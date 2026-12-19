"""Existing T05 SMS explanation computations, detached from model/file access.

These helpers do not establish completed T14 explanations for conversations.
"""
def coefficient_table(features, coefficients):
    features, coefficients = list(features), list(coefficients)
    if len(features) != len(coefficients):
        raise ValueError('Features and coefficients must align')
    return sorted([{'feature': f, 'coefficient': float(c)}
                   for f, c in zip(features, coefficients)],
                  key=lambda row: row['coefficient'])

def word_removal_variants(text):
    words = text.split()[:40]
    variants = [' '.join(words[:j] + words[j+1:]) for j in range(len(words))]
    return words, variants

def word_removal_deltas(original_score, changed_scores):
    """Original full-input score minus each truncated/removal variant score.

    The historical 40-word truncation can confound sensitivity; not causal.
    """
    return [float(original_score - changed) for changed in changed_scores]
