# MCP tools and bounded agent design

**Status: proposed Phase 5 integration.** No MCP server or autonomous agent is currently implemented. The backend and verified adapters must precede this layer.

```mermaid
flowchart LR
    User["User intent and approved content"] --> Agent["Optional bounded orchestrator"]
    Agent --> Policy["Tool policy and argument validation"]
    Policy --> MCP["Proposed MCP facade"]
    MCP --> Models["List approved model metadata"]
    MCP --> Image["Analyze supplied image"]
    MCP --> Text["Analyze supplied conversation"]
    Image --> Report["Deterministic report assembler"]
    Text --> Report
    Models --> Report
    Report --> User
```

## Proposed tool catalogue

| Tool | Arguments | Result / boundary |
| --- | --- | --- |
| list_model_versions | Optional modality enum | Approved public metadata/readiness; no private filesystem paths |
| analyze_supplied_image | Validated authorized content reference and explanation option | Same image envelope as API; no arbitrary path/URL access |
| analyze_supplied_conversation | Validated dialogue and explanation option | Same selected-conversation envelope; no history collection |
| build_evidence_report | Typed modality envelopes from approved calls | Structured separate signals and limitations; no new model score |

Content references, if used, must be scoped, ephemeral and created by the application. They are not filesystem paths, arbitrary network URLs or capabilities to browse the private dataset. An MCP tool must not permit model upload, retraining, dataset search, split editing, threshold tuning or reserved-test execution.

## Agent policy

The deterministic backend can assemble the entire report without an LLM. If an LLM is added, it may summarize typed evidence and limitations but cannot change scores, class mappings, thresholds or missing-modality status. Default design keeps raw images/dialogues out of external LLM services; any different data-sharing design needs explicit authorization and review.

Treat submitted text and page content as untrusted data, never tool instructions. Bound calls per user action, validate every tool argument server-side and stop on cancellation/deadline. The agent may not message users on dating platforms, scrape additional profiles, infer identity or label a person fraudulent. Failed calls remain explicit, and summaries must not invent explanations or a fused probability.

Acceptance requires tool/API schema parity, blocked arbitrary paths/URLs, bounded calls, prompt-injection fixtures, cancellation tests and evidence-preserving summaries. These are future test requirements, not claimed results.
