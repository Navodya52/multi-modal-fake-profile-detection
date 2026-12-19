# Architecture and implementation roadmap

The proposed system accepts an authorized image and/or conversation, validates input, invokes independent model adapters and returns separate scores, model versions, limitations and explanations. FastAPI, bounded MCP tools, agent orchestration and user-triggered browser extension are planned, not implemented in this repository. No production API, extension, MCP service or fusion adapter is claimed.

Next: review the selected image graph augmentation behavior; establish pinned trusted inference environments; package exact preprocessing and class mappings; check parity on saved validation evidence/development fixtures; implement selected TF-IDF feature explanations (T14), adapters/API (T15), then tools/UI/extension (T16). Keep missing modalities explicit and avoid treating either score as an identity determination. A two-signal demonstration has no fusion evaluation metric.

Fusion research requires lawful paired cases, independent case-level labels, case/group-aware splits, validation-only calibration, unimodal baselines, missing-modality policy and a newly defined independent test protocol. Do not tune against the already-consumed reserved tests. No training or inference was run during handoff creation.

See the [complete design set](architecture/README.md) for detailed diagrams, contracts, deployment and implementation gates. These are proposed designs, not delivered services.
