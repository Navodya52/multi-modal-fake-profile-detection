# Logical data and artifact design

**Status: logical metadata design, not a database migration.** The proposed initial service does not require a database of users, profiles, dialogues or images. Existing datasets/models remain in controlled private research storage.

```mermaid
erDiagram
    DATASET_VERSION ||--o{ SPLIT_MANIFEST : defines
    DATASET_VERSION ||--o{ EXPERIMENT_RUN : supports
    EXPERIMENT_RUN ||--o{ MODEL_ARTIFACT : produces
    EXPERIMENT_RUN ||--o{ METRIC_SET : records
    MODEL_ARTIFACT ||--o{ MODEL_SELECTION : referenced_by
    MODEL_SELECTION ||--o{ SERVING_VERSION : approves
    SERVING_VERSION ||--o{ EXPLANATION_POLICY : declares
    DATASET_VERSION {
        string version
        string manifest_hash
        string provenance_status
        string review_status
    }
    SPLIT_MANIFEST {
        string split
        string hash
        string grouping_policy
        int row_count
    }
    EXPERIMENT_RUN {
        string run_version
        string source_reference
        string environment_status
        string stage
    }
    MODEL_ARTIFACT {
        string relative_reference
        string sha256
        string format
        string preprocessing_reference
    }
    METRIC_SET {
        string split
        string scope
        string evidence_hash
    }
    MODEL_SELECTION {
        string policy
        float threshold
        string selection_hash
    }
    SERVING_VERSION {
        string modality
        string version
        string readiness_status
    }
    EXPLANATION_POLICY {
        string method
        string validation_status
    }
```

## Storage responsibilities

| Area | Contents | Publication/serving treatment |
| --- | --- | --- |
| Public research repository | Reviewed source, schemas, aggregate metrics, chart/provenance hashes | No raw subjects, weights or per-record outputs |
| Private research workspace | Original data, splits, runs, weights, executed notebooks and histories | Immutable research evidence; not a serving scratch directory |
| Read-only serving package | Approved selected artifact, tokenizer/preprocessor where required, minimal verified metadata | Provision privately; never accept model bytes from a request |
| Transient request context | Submitted inputs, intermediate arrays and explanation context | Bounded lifetime; no default durable store |
| Content-free telemetry | Outcome code, duration bucket, serving version and resource status | No submitted text, images, stable subject IDs or content hashes |

The current `models/model_registry.json` and `configs/private_artifacts.json` are evidence metadata, not a complete serving package manifest. The current TF-IDF preprocessor is embedded in its fitted private pipeline. Image preprocessing lives partly in the serialized graph and source; avoid double normalization. SMS tokenizer/config references belong to the auxiliary benchmark only.

## Lineage and version rules

Keep dataset version, split hash, source notebook/cell hash, run parameters, model bytes, class order, threshold and metric split distinct. A model version must not be inferred from a filename such as best_model alone. A serving version is approved only after trusted loading, preprocessing parity and runtime readiness checks. Historical results and current serving events are different records; serving events must not append themselves to reserved-test evidence.

Any later case-level research dataset introduces a separately governed case/group linkage. Do not create a durable personal-profile entity in the prototype merely because the future fusion protocol will need paired case labels.
