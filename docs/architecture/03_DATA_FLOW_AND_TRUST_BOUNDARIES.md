# Data flow and trust boundaries

**Status: proposed data-handling design.** These are requirements for implementation, not guarantees from a deployed service.

```mermaid
flowchart LR
    subgraph Untrusted["Untrusted content boundary"]
        ImageInput["Selected image bytes"]
        TextInput["Selected conversation text"]
    end
    subgraph Client["User-controlled client"]
        Preview["Preview / remove / edit / consent"]
    end
    subgraph Service["Transient analysis boundary"]
        Checks["Auth, limits, decode and schema checks"]
        Ephemeral["Bounded request memory"]
        ImagePath["Frozen image preprocessing and adapter"]
        TextPath["Frozen text preprocessing and adapter"]
        Output["Independent result envelopes"]
        Dispose["Release request content"]
        Checks --> Ephemeral
        Ephemeral --> ImagePath
        Ephemeral --> TextPath
        ImagePath --> Output
        TextPath --> Output
        Output --> Dispose
    end
    ImageInput --> Preview
    TextInput --> Preview
    Preview --> Checks
    Output --> View["User report"]
    Service -.-> Telemetry["Content-free operational counters"]
    Private["Trusted private artifacts"] --> ImagePath
    Private --> TextPath
```

## Data classification

| Data | Handling requirement |
| --- | --- |
| Submitted images/dialogues | Treat as sensitive even when a user believes content is public; transient processing only by default |
| Raw outputs/explanations | May reveal source words/images; same handling as submitted content |
| Model artifacts | Trusted private provisioning; never accepted as user input or exposed for download |
| Aggregate research metrics | Reviewed publication artifacts; separate from live results |
| Operational events | Request outcome, timing and model version only; avoid content, stable subject IDs and content hashes |
| Auth material | Server-managed; never embed a long-lived secret in extension code or public configs |

## Boundary controls

Client authority and server authorization are separate. A checkbox does not prove legal rights; submission requires an appropriate research/use policy. The client sends only the user-approved selection. The server validates again and rejects URL-fetching/model-upload requests. Image size limits must be checked before and after decode to bound compressed and expanded resources. Text bounds and supported dialogue format must be explicit.

The proposed default has no conversation/image database. Avoid payload logging in request middleware, tracing and exceptions. Temporary-file use, if required by a framework, must be isolated, access-restricted and cleaned on success, error and cancellation. Exact timing/retention promises require implementation verification; no guaranteed deletion claim is made here.

## Research-data ingestion is a separate workflow

Future paired-case collection requires explicit authorization, provenance, access policy, immutable raw evidence, group-aware case labels and a documented retention/deletion policy. Serving requests must not silently become training samples. Do not put conversation text, subject images, per-case identifiers or predictions in GitHub, logs or issue reports.
