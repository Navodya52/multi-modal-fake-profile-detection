# Browser extension and user experience design

**Status: proposed Phase 5 client.** No extension manifest, UI implementation or browser-specific compatibility test exists. A local web UI can exercise the same reviewed backend contract before extension integration.

```mermaid
flowchart LR
    Idle["Idle"] --> Action["User explicitly opens analysis"]
    Action --> Select["Select image / paste or select dialogue"]
    Select --> Preview["Preview and remove unnecessary content"]
    Preview --> Consent["Confirm authority and submit"]
    Consent --> Request["Call configured analysis endpoint"]
    Request --> Result["Separate result cards"]
    Result --> Explain["Optional method-labelled explanation"]
    Result --> Clear["Clear local request state"]
    Preview --> Clear
    Request --> Clear
```

## Permission and collection design

Use a user-triggered action and the narrowest capabilities required by the final interaction. Candidate browser permissions such as activeTab/scripting must be justified by implemented features; broad all-site/background collection is not part of this design. Manual upload/paste should remain available. Platform-specific selectors are optional adapters with their own consent/compatibility review, not a prerequisite for basic analysis.

Do not silently read entire chat histories, collect background messages, persist page content in extension storage or embed a backend secret in extension code. Show the configured endpoint and the content about to leave the browser. Failed requests must not trigger hidden resubmission or additional page collection.

## Proposed wireframe

```text
Analyze supplied content
  [ Choose image ]   [ Paste/select dialogue ]
  Input preview and remove/edit controls
  [ ] I am authorized to submit this content
  [ Analyze ]   [ Cancel / clear ]

Image signal                     Conversation signal
  model class and score            model class and score
  version / threshold              version / threshold
  availability / limitations       synthetic-data limitations
  optional explanation             explanation availability

Combined conclusion
  No validated fusion score is available.
  These signals do not establish a person's identity or intent.
```

## Presentation requirements

Use distinct states for missing input, unavailable model, validation error and completed analysis. Avoid a red/green verdict about a person. If one modality succeeds, preserve it in a partial report and explain the other failure. Label class scores as model outputs with unknown real-world calibration. Keep the original evaluation scope visible rather than displaying 99.42% as a confidence claim for a new conversation.

Optional exports require user action, explicit preview and redaction choice; do not include original content by default. Keyboard access, readable contrast, text alternatives and clear errors are design acceptance criteria. No completed usability or accessibility study is claimed.
