# High-level architecture

**Status: proposed system design.** Existing deliverables are research modules and evidence, not a running service. The prototype should help a consenting user inspect image and conversation signals with model provenance and clear limitations. It must not present an image class as proof of identity or combine independent scores into an unsupported fraud probability.

## System context

```mermaid
flowchart LR
    User["User with authority to submit content"]
    Researcher["Researcher / model custodian"]
    Client["Proposed web UI or browser extension"]
    System["Proposed research analysis system"]
    Store["Private controlled artifact storage"]
    Repo["Existing public research candidate"]
    User -->|Explicit preview and submission| Client
    Client -->|Authorized image and/or conversation| System
    System -->|Separate signals, explanations and limits| Client
    Client -->|Evidence report for user interpretation| User
    Researcher -->|Approved versioned artifacts| Store
    Store -->|Verified read-only provisioning| System
    Repo -->|Reviewed algorithms and metadata| System
```

There is no integration for autonomous scraping, contacting profile owners, obtaining hidden messages or identifying a person. Remote pages and arbitrary URLs are not model inputs; the client submits explicitly selected content bytes/text.

## Container view

```mermaid
flowchart TB
    subgraph ClientBoundary["Client boundary - proposed"]
        UI["User-triggered UI / extension"]
        Preview["Input preview, edit and consent"]
        UI --> Preview
    end
    subgraph ServiceBoundary["Service boundary - proposed"]
        API["FastAPI request gateway"]
        Guard["Authorization, input limits and validation"]
        Coordinator["Independent modality coordinator"]
        Image["Image runtime / adapter"]
        Text["Conversation runtime / adapter"]
        XAI["Explanation services"]
        Report["Deterministic evidence-report assembler"]
        API --> Guard --> Coordinator
        Coordinator --> Image
        Coordinator --> Text
        Image --> Report
        Text --> Report
        Image -.-> XAI
        Text -.-> XAI
        XAI -.-> Report
    end
    subgraph PrivateBoundary["Private provisioning boundary"]
        Registry["Selected artifact registry and policies"]
        Weights["Read-only trusted model packages"]
        Registry --> Weights
    end
    Preview --> API
    Weights --> Image
    Weights --> Text
    Report --> UI
    MCP["Optional future MCP facade"] --> API
    Agent["Optional bounded agent"] --> MCP
```

## Runtime responsibilities and scope

| Element | Existing evidence | Proposed runtime responsibility |
| --- | --- | --- |
| Image component | Selected lighting ResNet50, config, locked hash, saved test | Exact preprocessing and class mapping; no account-identity assertion |
| Conversation component | TF-IDF/full fitted private pipeline and selection hash | Frozen text handling; Genuine/Romance_Scam class score |
| Explanation component | Exploratory image Grad-CAM and SMS sensitivity methods | Image parity-checked attribution; selected-conversation T14 remains pending |
| Report | Separate immutable aggregate results | Preserve independent signals, versions, missing modalities and limitations |
| SMS | Separate benchmark and model artifacts | Research documentation only; no substitution for dating-conversation model |
| Fusion | No paired-case evaluation | Separate future protocol; disabled in current system design |

All final research thresholds are 0.5. The API must treat them as versioned model policy rather than a user-adjustable risk slider. Class scores are not established as calibrated real-world fraud probabilities.

## Design constraints

1. No training, split creation or reserved-test evaluation in serving processes.
2. Provision only trusted, hash-verified artifacts; public clients cannot upload model files.
3. Keep TensorFlow and classical-text dependencies separable until environments are validated.
4. Raw submissions are transient by default; durable research storage is an independently authorized workflow.
5. Missing/unavailable modalities are explicit; no fallback score is invented.
6. No latency, capacity, security-compliance or deployment claim is made without implementation measurements.

Image augmentation behavior, complete environment locks and inference parity are unresolved implementation gates. See [deployment](07_DEPLOYMENT_AND_OPERATIONS.md) and [decisions](12_DECISIONS_AND_IMPLEMENTATION_PLAN.md).
