# Deployment and operational design

**Status: proposed topology.** No containers, cloud service, TLS endpoint, queue, monitoring deployment or performance benchmark is provided by this documentation.

```mermaid
flowchart TB
    Client["Authorized UI / extension"] --> Edge["Proposed authenticated HTTPS entry"]
    Edge --> API["Gateway process: request policy and report assembly"]
    API --> Image["Isolated image runtime: TensorFlow environment"]
    API --> Text["Isolated text runtime: sklearn environment"]
    subgraph Host["Controlled host or private deployment"]
        API
        Image
        Text
        ImageMount["Read-only selected image package"] --> Image
        TextMount["Read-only fitted text package"] --> Text
        Config["Server-managed policy/configuration"] --> API
        Config --> Image
        Config --> Text
        API -.-> Ops["Content-free operational monitoring"]
    end
```

Separate processes/environments are the initial design preference because recorded image and text dependencies are not a verified combined lock. This does not require separate machines. An in-process deployment can be considered only after compatibility/resource tests; no topology is claimed to meet a measured latency or concurrency target.

## Startup and runtime policy

1. Load server policy from controlled configuration; validate limits and allowed model versions.
2. Resolve selected package references from the server registry, never from request fields.
3. Verify expected hashes and class/preprocessing metadata before trusted loading.
4. Initialize the required runtime. A hash mismatch or missing dependency blocks that modality.
5. Run approved development-fixture readiness/parity checks; never rerun reserved tests.
6. Expose per-modality readiness. Bound requests, memory, concurrency and explanation work.
7. On failure, isolate the modality and return explicit availability status; no substitute model is selected automatically.

## Proposed configuration categories

| Category | Needed values |
| --- | --- |
| Artifacts | Approved relative reference, expected hash, class order, preprocessing version and threshold |
| Input bounds | Compressed bytes, decoded pixel count, dimensions, text length and supported formats |
| Resources | In-flight requests per runtime, request/explanation timeout, memory policy |
| Transport | Allowed origins, authentication/session policy and deployment endpoint |
| Privacy | Raw payload logging disabled, transient-storage cleanup, optional export policy |
| Readiness | Required modality policy, approved fixture references and explanation availability |

Concrete resource limits and service objectives remain open until empirical profiling. TF-IDF request bounds must not introduce silent text truncation; rejection or an explicitly validated preprocessing change is preferable. Transformer truncation belongs to the recorded benchmark configuration, not the selected TF-IDF runtime.

## Operations and maintenance

Track aggregate error rates, latency and memory without recording submitted content. Preserve signed-off package/version metadata during rollback; replacement requires approval and development parity checks rather than selecting a model based on test results. Disable dependency auto-download/model auto-discovery in serving. Document temporary-data cleanup under cancellation and crashes. Infrastructure backup, if introduced, must exclude transient submissions by default.

Current blockers: image graph augmentation semantics, missing full dependency/GPU locks, historical image path assumptions, trusted binary loading not performed, and adapter parity not tested. The absent reviewed-fixed SMS trainer is a reproduction gap but is not a reason to substitute SMS for conversation inference.
