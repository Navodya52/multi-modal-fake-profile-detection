# Design-to-evidence traceability

The architecture is constrained by existing evidence. Planned components are not represented as implemented classes/services. Paths below are public repository references; private artifact locations are safe relative metadata only.

| Design area | Existing evidence | Remaining gap |
| --- | --- | --- |
| Selected image | [Model registry](../../models/model_registry.json), [model cards](../../models/MODEL_CARDS.md), [saved test](../../results/image/selected_reserved_test_metrics.json) | Trusted runtime loading, augmentation semantics and adapter parity |
| Image preprocessing/training | [Image helpers](../../src/preprocessing/image.py), [baselines](../../src/training/image_baselines.py), [ablations](../../src/training/image_ablations.py) | Recorded manifest path environment and complete dependency lock |
| Selected conversation | [Artifact references](../../configs/private_artifacts.json), [saved test](../../results/conversation/selected_reserved_test_metrics.json) | Trusted fitted-pipeline loading and exact serving preprocessing |
| Conversation methods | [Preprocessing](../../src/preprocessing/conversation.py), [training](../../src/training/conversation.py) | Runtime adapter and selected-conversation T14 explanation |
| Explanation methods | [Image Grad-CAM](../../src/explainability/image.py), [SMS sensitivity](../../src/explainability/text.py) | Image parity/augmentation review; SMS methods do not establish conversation T14 |
| Robustness | [Saved T11 tables](../../results/conversation/robustness/), [historical source](../../src/research/conversation/conversation_robustness.py) | External real-world and transformer generator-transfer evaluation |
| Data and grouping | [Schemas](../../data/schemas/), [class counts](../../data/class_distributions.csv), [methodology](../datasets_and_methodology.md) | Complete rights/provenance; heuristic independence limitations |
| Code lineage | [Notebook/cell hashes](../reproducibility/code_provenance.json) | No clean end-to-end numerical reproduction claim |
| Local validation | [Phase 3 checks](../reproducibility/PHASE3_VALIDATION.md), [publication gate](../../scripts/validate_repository.py) | Does not validate a service that has not been built |
| Reproduction | [Order and blockers](../reproducibility/reproduction.md), [dependency evidence](../../requirements/README.md) | Missing SMS reviewed-fixed trainer; incomplete environments |
| API/MCP/agent/extension | Design documents 05/08/09 in this directory | Proposed only; no corresponding runtime implementation |
| Multimodal fusion | [Future protocol](10_MULTIMODAL_RESEARCH_DESIGN.md) | No paired dataset, calibrated fusion or evaluation result |

Saved final test accuracies remain image 58.82%, synthetic-conversation TF-IDF/full 99.42%, and auxiliary SMS DistilBERT 99.05%. These are separate experiments, not deployment performance or multimodal accuracy. This documentation update did not alter models, datasets, splits, source algorithms or metric evidence.
