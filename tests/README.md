# Actual safe test coverage

Latest Phase 3 run: **56 passed, 2 skipped, 0 failures, 0 errors** (58 collected). Fixtures are invented inline examples and temporary files; no private records, weights or reserved observations are used.

Coverage: pipe/inline conversation parsing and malformed input, original feature counts/word boundaries/schema, group leakage and training-subset guards, frozen threshold boundaries and finite probability checks, confusion orientation/alignment, SMS coefficient ordering/word removal/truncation/delta signs, modular import safety under blocked ML imports, CLI help and refusal without training opt-in, publication gate rejection of weights/images/record predictions/notebook outputs, and SVG label escaping/value validation.

Two optional tests are skipped: original sklearn metrics (NumPy/scikit-learn absent) and random-initialized CNN shape construction (TensorFlow absent). No model was loaded or trained. Gradient/transformer numerical parity and full training reproducibility were not tested. Safe command from root: `python -B -m pytest -q -p no:cacheprovider`. See ../docs/reproducibility/PHASE3_VALIDATION.md.
