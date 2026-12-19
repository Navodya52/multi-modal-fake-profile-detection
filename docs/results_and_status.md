# Verified results and current status

| Track | Selected model | Validation accuracy | Reserved-test accuracy | Reserved-test macro-F1 | Test N |
| --- | --- | --- | --- | --- | --- |
| Image classification | ResNet50 lighting | 68.30% | 58.82% | 58.68% | 306 |
| Synthetic conversations | TF-IDF + Logistic Regression/full | 99.42% | 99.42% | 99.41% | 171 |
| SMS spam benchmark | DistilBERT | 98.76% | 99.05% | 97.48% | 734 |

Threshold is 0.5 in the final selections. DistilBERT balanced achieved 100% on the internal conversation validation split, but the recorded final selection is TF-IDF/full, citing cost and generator-holdout diagnostics. The SMS experiment is separate from romance conversations. No result is a multimodal fusion metric.

Conversation test confusion: [[83, 1], [0, 87]]. Image test Fake recall is 56.25%, ROC-AUC 0.6361454. Conversation test scam recall is 100%, ROC-AUC 0.9995895. Synthetic conversation performance does not establish real-world dating-platform validity.

The newest executed mixed SMS/conversation notebook contains T12 selection and T13 held-out test evidence; earlier documentation claiming test is pending is superseded. Hash links support the recorded workflow, but no independent signed log proves that reserved tests were never inspected elsewhere.

T14: selected-conversation explanations are pending / not established by available evidence. Image Grad-CAM and SMS explanation outputs exist; they do not establish completion of explanations for the selected TF-IDF conversation model. T15 adapters/FastAPI and T16 MCP/agent/browser extension are pending. Paired multimodal data collection, calibrated fusion and evaluation are pending. Supervisor review remains outstanding.

The selected image Keras graph serializes RandomBrightness and RandomContrast with inbound training=true. Its runtime effect has not been tested. Inspect in a trusted pinned environment on development fixtures before integration; do not silently change the model or rerun the consumed reserved tests.
