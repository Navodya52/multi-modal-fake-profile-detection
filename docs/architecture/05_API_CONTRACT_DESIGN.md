# Proposed API contract

**Status: design only.** Endpoints, response fields and status codes below are proposed; no API server or OpenAPI implementation exists. Contract version 1 is a design label, not a deployed version.

## Endpoint catalogue

| Method and route | Input | Result |
| --- | --- | --- |
| GET /v1/health/live | None | Process liveness; no model loading |
| GET /v1/health/ready | None | Per-modality readiness and overall policy state |
| GET /v1/models | None | Approved public model versions, modality, scope, threshold and limitations |
| POST /v1/analyze-image | Multipart JPEG plus options | Image-class result; no account-fraud verdict |
| POST /v1/analyze-conversation | JSON dialogue text plus options | Genuine/Romance_Scam class result |
| POST /v1/analyze-profile | Multipart optional image plus optional dialogue/options | Independent modality envelopes; no combined score |

At least one modality is required for a profile report. Initial image support should match the verified JPEG/RGB path; additional formats require explicit preprocessing/parity validation. File URL fetching, model upload and caller-selected artifact paths are out of scope. Maximum upload/text/dimension/concurrency bounds are required configuration values; measured values remain to be chosen before deployment.

## Result envelope semantics

```json
{
  "schema_version": "design-v1",
  "status": "complete | partial | failed",
  "image": {
    "status": "ok | missing | unavailable | error",
    "model_version": "approved registry version",
    "positive_class": "Fake",
    "class_score": "number in [0,1], present only on success",
    "score_kind": "uncalibrated_class_score",
    "threshold": 0.5,
    "explanation_status": "available | not_requested | unavailable",
    "limitations": ["image class does not establish account identity"]
  },
  "conversation": {
    "status": "ok | missing | unavailable | error",
    "model_version": "approved registry version",
    "positive_class": "Romance_Scam",
    "class_score": "number in [0,1], present only on success",
    "score_kind": "uncalibrated_class_score",
    "threshold": 0.5,
    "explanation_status": "available | not_requested | unavailable",
    "limitations": ["held-out synthetic evaluation; real-world validity unknown"]
  },
  "fusion": {
    "status": "unsupported",
    "reason": "no validated paired-case multimodal model"
  }
}
```

This is an annotated design template, **not a valid instance schema or an observed response**. Strings naming numeric/status alternatives describe types, not fake scores. A future typed schema should omit score/threshold prediction fields when analysis did not succeed. Predicted labels must follow registry class order; success must not imply that a person is fake. Responses must not echo input content or private storage paths by default.

## Errors and partial results

| Condition | Proposed status | Semantics |
| --- | --- | --- |
| Invalid format, missing required modality or unsupported dialogue | 422 | Reject before inference |
| Authentication/authorization failure | 401/403 | No content or artifact details disclosed |
| Request exceeds configured size | 413 | No partial inference |
| Unsupported media type | 415 | No silent format conversion |
| Rate/concurrency limit | 429 | Bounded retry guidance |
| Required modality unavailable | 503 | No fake default score |
| Request deadline exceeded | 504 | Cancel/release context; do not retry model execution blindly |
| Internal failure | 500 | Safe error code, no payload/path traceback |
| Profile report with one successful supplied modality | 200 + partial envelope | Successful modality retained; failed modality explicit |

No persistence or retry-idempotency guarantee is assumed. If such behavior is later needed, define an explicit policy that does not retain sensitive content implicitly. Auth mechanism, extension session lifecycle, CORS origin policy and concrete limits are open implementation decisions.
