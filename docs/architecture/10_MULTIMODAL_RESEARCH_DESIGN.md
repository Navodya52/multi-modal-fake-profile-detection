# Future multimodal research and evaluation design

**Status: future protocol, not completed research.** Current image and conversation datasets are independent. Their test accuracies cannot be averaged into a multimodal accuracy, and unrelated records must not be paired to manufacture a fusion dataset.

```mermaid
flowchart LR
    Authority["Lawful paired-case collection and provenance"] --> Cases["Paired image and dialogue cases with independent labels"]
    Cases --> Groups["Case / participant / source grouping"]
    Groups --> Split["Frozen group-aware train / validation / independent test"]
    Split --> Unimodal["Predefined unimodal baselines"]
    Unimodal --> Candidates["Predeclared fusion candidates"]
    Candidates --> Validate["Validation-only selection and calibration"]
    Validate --> Freeze["Freeze features, policy and artifacts"]
    Freeze --> Test["Evaluate once on new independent paired test"]
    Test --> Limits["Report uncertainty, subgroups and external limits"]
```

## Required dataset design

Define what a case and its label represent before collection. A manipulated face label is not an account-level scam label. Record pairing authority, label source/reviewer policy, scenario/source lineage and participant/near-duplicate relationships. Split at a grouping level that prevents the same case/person/template family from leaking across partitions; document residual unknown relationships. Label adjudication and supervisor review precede any claim of validated account-level detection.

## Candidate experiments to predeclare

| Candidate | Role | Constraints |
| --- | --- | --- |
| Image-only baseline | Establish paired-case image signal | Same held-out cases and labels as fusion study |
| Conversation-only baseline | Establish text signal | Same protocol; acknowledge synthetic-to-real shift |
| Simple late combination | Transparent fusion reference | Weights/rule chosen on training/validation only |
| Learned late fusion | Combine approved modality outputs | Training-only learning; validation-only calibration/selection |
| Missing-modality policy | Handle absent/unavailable input | Explicit tested behavior; do not fabricate a score |

These are proposed candidates, not selected algorithms or contributions. Cross-fitting or another leakage-controlled design may be needed if a meta-model is trained on outputs from models fitted on the same training cases; define that protocol before running experiments. Existing selected models can be candidate frozen baselines, subject to rights and domain suitability, not assumed optimal for new case labels.

## Evaluation plan

Predeclare the primary metric and positive-class meaning, then report accuracy, macro-F1, positive recall/precision, confusion matrix and ranking metrics where both classes/support permit. If a probability claim is made, evaluate calibration explicitly. Plan uncertainty estimates at the independent group/case level and report sample sizes; no confidence interval value is invented here. Evaluate source/provider/domain shift, missing modalities and relevant label-reviewed subgroups when lawful support exists.

Use a new reserved paired-case test under the approved protocol. Existing image, SMS and synthetic-conversation tests are already consumed and must not become fusion validation or a source of tuned thresholds. No collection size, performance target, improvement or statistical significance is claimed before study design approval and actual results.
