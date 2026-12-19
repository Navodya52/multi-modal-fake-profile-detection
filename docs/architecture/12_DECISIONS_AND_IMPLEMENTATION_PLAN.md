# Architecture decisions and implementation plan

**Status: proposed design decisions awaiting implementation validation.** No ADR here retroactively changes a saved experiment.

| Decision | Rationale | Consequence / revisit condition |
| --- | --- | --- |
| ADR-01: separate independent signals | No paired-case model or fusion validation exists | No combined probability; revisit only after approved fusion evaluation |
| ADR-02: separate research and serving | Frozen evidence must not be modified by requests | Training helpers are not startup code; read-only provisioned model packages |
| ADR-03: isolate image/text environments initially | No verified combined dependency lock | Additional process/API boundary; consolidate only after measured compatibility |
| ADR-04: deterministic report core | Report assembly does not require an LLM | Optional agent summarizes typed evidence without changing scores |
| ADR-05: transient content by default | Submitted images/dialogues can be sensitive | No default subject database; durable research collection is separately governed |
| ADR-06: freeze class order/threshold/preprocessing | Original selection protocol and hashes matter | No user tuning or automatic fallback model selection |
| ADR-07: expose bounded tools over the same service | Avoid duplicated inference/privacy logic | MCP/extension rely on validated backend contracts |
| ADR-08: do not publish private artifacts | Data/weights/outputs have access/rights constraints | Public registry contains safe references/hashes; provisioning remains private |

## Implementation phases and completion gates

| Phase | Deliverable | Completion evidence |
| --- | --- | --- |
| Research engineering (existing) | Traceable modules, source-only notebooks, aggregate evidence and documentation | Phase 3 validation report; dependencies/skips/gaps explicit |
| T14 selected-conversation explanation | Verified feature explanation for the actual selected pipeline | Trusted artifact, correct preprocessing/class direction, validation examples and limitations |
| Phase 4 / T15 | Exact image/text adapters and FastAPI contracts | Hash checks, input limits, development parity, readiness/error tests and no reserved-test reuse |
| Phase 5 / T16 | MCP facade, bounded agent and user-triggered UI/extension | Tool/API parity, capability limits, consent/collection tests and separate-signal reporting |
| Phase 6 | Paired-case multimodal research | Authorized dataset, independent labels/groups, frozen protocol and actual independent evaluation |

## Open decisions before backend implementation

- Resolve image serialized augmentation semantics without silently changing the selected model.
- Establish trusted image/classical-text environments and approved development fixtures.
- Decide authentication/session management, allowed client origins and concrete resource limits.
- Choose model provisioning and runtime communication approach; no cloud provider or queue is required by the design.
- Define the typed API schemas and extension compatibility scope, with no raw-content persistence by default.
- Restore the missing reviewed-fixed SMS trainer for reproduction claims; it is not needed as a substitute dating model.
- Confirm source/model/data publication/use rights and supervisor-review status.

No latency, capacity, calibrated score, completed fusion result or service-security outcome is claimed. Existing image/text/SMS reserved tests remain consumed evidence, not implementation tuning fixtures.
