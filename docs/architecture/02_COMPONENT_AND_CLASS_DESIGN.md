# Component and class design

**Status: proposed interfaces.** Names below specify responsibilities; corresponding application classes have not been implemented. Existing modules in `src/` are research functions, not these runtime components.

```mermaid
flowchart LR
    Transport["API / MCP transports"] --> Validation["Request policy and validated inputs"]
    Validation --> Service["AnalysisService"]
    Service --> I["ImageAdapter interface"]
    Service --> C["ConversationAdapter interface"]
    Service --> E["ExplanationProvider interfaces"]
    Service --> R["EvidenceReportBuilder"]
    I --> Registry["ArtifactRegistry"]
    C --> Registry
    E --> Registry
    Registry --> Storage["Read-only artifact access"]
    I -.-> ExistingImage["Existing image research functions"]
    C -.-> ExistingText["Existing conversation preprocessing"]
```

Dependency direction is transport -> application service -> adapter contracts -> trusted artifact/runtime implementation. Model-specific dependencies must not leak into request schemas or MCP contracts. An optional agent consumes those contracts and cannot mutate adapters or training state.

```mermaid
classDiagram
    class AnalysisRequest {
        request_version
        optional_image
        optional_conversation
        explanation_requested
    }
    class AnalysisService {
        analyze(validated_request)
    }
    class ArtifactRegistry {
        resolve_selected(modality)
        verify_manifest()
    }
    class ImageAdapter {
        analyze(validated_image)
        readiness()
    }
    class ConversationAdapter {
        analyze(validated_text)
        readiness()
    }
    class ExplanationProvider {
        explain(analysis_context)
    }
    class ModalityResult {
        status
        predicted_class
        class_score
        threshold
        model_version
        limitations
    }
    class EvidenceReport {
        image_result
        conversation_result
        explanation_status
        fusion_status
    }
    AnalysisRequest --> AnalysisService
    AnalysisService --> ImageAdapter
    AnalysisService --> ConversationAdapter
    AnalysisService --> ExplanationProvider
    ImageAdapter --> ArtifactRegistry
    ConversationAdapter --> ArtifactRegistry
    ImageAdapter --> ModalityResult
    ConversationAdapter --> ModalityResult
    EvidenceReport o-- ModalityResult
```

## Interface invariants

| Contract | Required invariant |
| --- | --- |
| ValidatedImage | Decoded, bounded JPEG RGB content; dimensions and orientation policy checked before model allocation |
| ValidatedConversation | Complete submitted dialogue under configured size bounds; text transforms match the selected pipeline |
| ArtifactRegistry | Fixed selected version, expected hash, class order, threshold and preprocessing metadata; no arbitrary path from a request |
| ImageAdapter | Resize/preprocessing matches verified research behavior; do not normalize twice or silently disable augmentation |
| ConversationAdapter | Use existing fitted vectorizer/estimator; no request-time fitting or vocabulary updates |
| ExplanationProvider | Returns method/version/status; fails explicitly if unavailable or reconstruction parity fails |
| ModalityResult | Ready/unavailable/error/missing are distinct; no score when inference did not complete |
| EvidenceReport | Separate modality results; `fusion_status` is unsupported until a validated paired model exists |

Feature contribution explanations for selected TF-IDF/full require T14 implementation and validation. Existing SMS coefficients are global feature associations, not proof of completed per-conversation explanations. No interface above changes the original model algorithm.

## Proposed package boundaries

Future adapters can be added under an application package alongside existing research modules. API, MCP and UI packages should depend on transport-neutral schemas. Historical scripts stay in their research namespace; the application must not import notebook setup or execute a training runner to initialize a model.
