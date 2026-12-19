# Research methodology

See ../datasets_and_methodology.md, ../../data/schemas/, ../../data/class_distributions.csv and ../../models/MODEL_CARDS.md. Distinct image, synthetic-dialogue and SMS populations must remain separate. Exact known groups/image hashes and conversation IDs/normalized text showed no cross-split overlap in Phase 1; grouping is heuristic, not proof of semantic or identity independence. Approximate provider balancing uses training only. Fit preprocessing on training only. Select by validation evidence and lock thresholds before test.

No external real dating-platform validation, paired-case multimodal dataset, calibrated fusion, confidence intervals or causal explanation validation is established. Keep historical random image splits and provisional SMS threshold searches separate from final group-aware/threshold-0.5 evidence. Full chronological and reproduction constraints are documented, not repaired by inventing experiments.
