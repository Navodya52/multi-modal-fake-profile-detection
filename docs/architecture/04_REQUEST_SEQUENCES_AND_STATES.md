# Request sequences and state design

**Status: proposed workflows.** No running API, queue or inference adapter is implied.

## User-triggered profile report

```mermaid
sequenceDiagram
    actor User
    participant UI as Client UI
    participant API as API gateway
    participant Policy as Input policy
    participant Image as Image adapter
    participant Text as Conversation adapter
    participant Report as Report builder
    User->>UI: Select content and review preview
    User->>UI: Explicitly approve submission
    UI->>API: Submit image and/or conversation
    API->>Policy: Authorize and validate bounds/formats
    alt Invalid or unauthorized
        Policy-->>API: Safe structured rejection
        API-->>UI: Error without echoing content
    else Valid input
        par Image supplied
            API->>Image: Analyze validated image
            Image-->>Report: Result or unavailable/error status
        and Conversation supplied
            API->>Text: Analyze validated dialogue
            Text-->>Report: Result or unavailable/error status
        end
        Report-->>API: Separate signals; unsupported fusion status
        API-->>UI: Evidence and limitations
        UI-->>User: Render per-modality results
        API->>API: Release transient inputs
    end
```

Absent branches are marked missing, not scored. If a supplied modality fails and the other succeeds, a profile-report response may be partial; a direct failed modality endpoint returns an error. Request-wide validation failure rejects the request before inference.

## Optional explanation

```mermaid
sequenceDiagram
    participant UI as Client
    participant Service as Analysis service
    participant Adapter as Modality adapter
    participant XAI as Explanation provider
    UI->>Service: Analyze with explanation requested
    Service->>Adapter: Perform supported modality analysis
    Adapter-->>Service: Result and transient analysis context
    Service->>XAI: Explain the same model/version/context
    alt Method and parity checks available
        XAI-->>Service: Method-labelled explanation
    else Unsupported or parity failure
        XAI-->>Service: Unavailable explanation with reason
    end
    Service-->>UI: Result plus explicit explanation status
```

No fabricated explanation is returned if T14 or image parity checks are incomplete. Attribution artifacts must not become persistent public assets automatically.

## Request lifecycle

```mermaid
stateDiagram-v2
    [*] --> Received
    Received --> Rejected: auth or schema failure
    Received --> Validated: policy passes
    Validated --> Running: required adapter ready
    Validated --> Unavailable: adapter not ready
    Running --> Complete: all supplied modalities succeed
    Running --> Partial: at least one succeeds
    Running --> Failed: none succeeds
    Running --> Cancelled: cancellation or deadline
    Complete --> Released
    Partial --> Released
    Failed --> Released
    Cancelled --> Released
    Rejected --> Released
    Unavailable --> Released
    Released --> [*]
```

## Model lifecycle

```mermaid
stateDiagram-v2
    [*] --> Unprovisioned
    Unprovisioned --> Verifying: trusted package supplied
    Verifying --> Blocked: hash or metadata mismatch
    Verifying --> Warming: verification passes
    Warming --> Blocked: environment or parity failure
    Warming --> Ready: approved readiness checks pass
    Ready --> Unavailable: process or resource failure
    Unavailable --> Verifying: explicit restart
    Ready --> Retired: approved version replacement
    Retired --> [*]
```

Liveness and readiness differ. A healthy gateway must not advertise an unverified modality as ready. Warm-up and parity checks use approved development fixtures; they must not rerun consumed reserved tests.
