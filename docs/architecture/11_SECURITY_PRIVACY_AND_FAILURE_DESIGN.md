# Security, privacy and failure-handling design

**Status: requirements for future implementation.** This is not a completed penetration test, compliance assessment or guarantee of confidentiality.

| Threat / failure | Proposed control | Acceptance evidence needed |
| --- | --- | --- |
| Unapproved/background collection | Explicit selection, preview and consent; no autonomous collection | UI/extension interaction tests |
| Payloads in logs/errors | Content-free telemetry; safe structured errors | Log/trace/exception inspection with synthetic fixtures |
| Oversized or malformed input | Bounded compressed/decoded image resources, text length and decode validation | Malformed/oversized input tests |
| Arbitrary URL/path access | Accept submitted content or scoped ephemeral references only | Rejected arbitrary-path/URL fixtures |
| Untrusted model deserialization | Server-controlled provisioning and exact hash/version verification | Startup rejection tests with harmless fixtures |
| Dependency/model auto-download | Controlled installed runtime and explicit trusted artifacts | Offline startup/readiness tests |
| Unverified preprocessing | Model/version-specific parity gate | Development-fixture numerical parity, not reserved tests |
| Image augmentation inconsistency | Inspect serialized graph behavior; preserve evidence | Trusted runtime review and reproducibility measurements |
| Agent prompt injection | Content treated as data; schema/policy-checked bounded tools | Synthetic adversarial instruction fixtures |
| One modality fails | Partial result or explicit unavailable error | No fabricated score/fusion fallback |
| Explanation failure | Independent explanation status; preserve available model result | Gradient/parity/error handling tests |
| Request cancellation/crash | Release transient state; verify temp-file cleanup | Cancellation/restart/resource tests |
| Score misinterpretation | Explain scope and calibration limits; no identity verdict | Report contract and UX review |
| Dataset/test contamination | Serving cannot train or mutate research evidence | Separation of runtime and frozen research storage |

Authorization policy must apply to each route/tool, not only the client. Choose session/token management before deployment; public extension code cannot keep a long-lived secret. Restrict origins and server-side capabilities to the intended deployment. Raw content export/storage, external LLM sharing and paired-case research collection require separate explicit choices and review.

Operational alerts should carry event categories and versions, not original text/images or private storage paths. A missing modality, unsupported format, blocked package, timeout and model inference error are different conditions. User-facing errors must be actionable without exposing tracebacks or echoing the supplied conversation.

The current local publication gate checks repository files and does not validate these future service controls. Source/data rights, supervisor review and scientific validity remain separate from technical security measures.
