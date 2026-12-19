# Architecture and design documentation

This design set describes the intended research prototype and its future implementation. **Research modules and saved results exist; adapters, backend, MCP server, agent, extension and fusion are proposed.** Diagrams describe design intent, not deployed infrastructure. No model or API was run to produce these documents.

| Design | Contents |
| --- | --- |
| [High-level architecture](01_HIGH_LEVEL_ARCHITECTURE.md) | System context, containers, modality boundaries and current versus future scope |
| [Components and classes](02_COMPONENT_AND_CLASS_DESIGN.md) | Responsibilities, adapter interfaces and dependency direction |
| [Data flow and trust](03_DATA_FLOW_AND_TRUST_BOUNDARIES.md) | Data movement, validation, private artifacts and retention |
| [Sequences and states](04_REQUEST_SEQUENCES_AND_STATES.md) | Analysis, explanation, failure and model lifecycle workflows |
| [API contract](05_API_CONTRACT_DESIGN.md) | Proposed endpoints, response semantics, errors and versioning |
| [Data and artifact design](06_DATA_AND_ARTIFACT_DESIGN.md) | Logical metadata relationships, lineage and storage separation |
| [Deployment and operations](07_DEPLOYMENT_AND_OPERATIONS.md) | Proposed development/deployment topology and operational controls |
| [MCP and agent](08_MCP_AND_AGENT_DESIGN.md) | Bounded tool contracts, orchestration and report assembly |
| [Extension and UX](09_BROWSER_EXTENSION_AND_UX.md) | User-triggered browser flow, permissions and wireframes |
| [Multimodal research](10_MULTIMODAL_RESEARCH_DESIGN.md) | Future paired-case protocol, baselines and evaluation gates |
| [Security and failures](11_SECURITY_PRIVACY_AND_FAILURE_DESIGN.md) | Threat/mitigation matrix, privacy defaults and failure handling |
| [Decisions and implementation](12_DECISIONS_AND_IMPLEMENTATION_PLAN.md) | Architecture decisions, unresolved choices and phase acceptance gates |
| [Design traceability](13_DESIGN_TRACEABILITY.md) | Links from each design area to actual repository evidence |

## Reading order

Start with the high-level architecture, then components, sequences and API. Read privacy/deployment before building the backend, and MCP/extension before Phase 5. Multimodal fusion is a separate future research protocol, not the current profile-report route.

## Status legend

- **Existing evidence:** audited research code, private selected artifacts, immutable saved outputs, schemas and provenance.
- **Proposed:** a specified component/interface with no implementation or deployment claim.
- **Blocked/unverified:** unresolved dependency, path, artifact or scientific issue requiring explicit validation.
- **Future research:** a protocol requiring new lawful data and independent evaluation.

The selected research models remain image ResNet50 lighting, synthetic-conversation TF-IDF/full and auxiliary SMS DistilBERT. SMS is excluded from the proposed dating-profile inference path. No calibrated account-fraud probability or validated multimodal model is available. See [traceability](13_DESIGN_TRACEABILITY.md) for evidence and [model cards](../../models/MODEL_CARDS.md) for limitations.
