# Multi-Modal Fake Profile Detection - Research Engineering Repository

**Research title:** Multi-Modal Fake Profile Detection Using Conversational Behavior and Profile Image Analysis in Online Dating Platforms.

The research studies face-image classification and synthetic conversational scam signals as separate components toward a future dating-platform assistance system. The repository contains traceable reusable research code, source-only notebook histories, saved aggregate results and reproducibility documentation. It does not deliver a deployed detector or validated multimodal fusion model.

| Research track | Selected model | Validation accuracy | Saved reserved-test accuracy | Test N |
| --- | --- | --- | --- | --- |
| Image classification | ResNet50 lighting | 68.30% | **58.82%** | 306 |
| Synthetic conversations | TF-IDF + Logistic Regression/full | 99.42% | **99.42%** | 171 |
| Separate SMS benchmark | DistilBERT | 98.76% | **99.05%** | 734 |

These are existing observed results, not outputs of new Phase 3 runs. See [model cards](models/MODEL_CARDS.md), [aggregate evidence](results/), [status](docs/results_and_status.md) and [figure provenance](results/figures/FIGURE_MANIFEST.json). Internal conversation DistilBERT balanced validation reaches 100%, but the recorded final choice is TF-IDF/full; do not conflate best internal validation with final selection.

## Methodology and evidence

Image data use known relationship groups and exact image hashes with a 1,429/306/306 split. Synthetic conversations combine a 1,000-row generated batch and 200-row pilot into 856/173/171; the 710-row approximately provider-balanced subset uses training only. Text models include 21-feature behavioral LR, TF-IDF LR and DistilBERT. Development diagnostics include generator holdouts, candidate-label sensitivity and provider/structure controls. SMS uses a separate 3,666/727/734 spam benchmark. Training-only fitting, validation selection, threshold 0.5 and frozen artifact hashes define the recorded protocol. [Schemas/distributions](data/) and [methodology](docs/methodology/) document these populations separately.

## Repository and provenance

```text
requirements/             recorded versions, unknowns and local test requirements
configs/                  portable metadata and private relative artifact references
data/schemas/             schema metadata only; no private records
models/                   model cards and selected artifact hashes; no binaries
notebooks/                source-only original histories and derived method guides
src/preprocessing/        conversation/image helpers and split validators
src/training/             genuine historical baseline/ablation/training routines
src/evaluation/           original sklearn metrics and integrity helpers
src/explainability/       existing SMS sensitivity and image Grad-CAM methods
src/research/             unchanged historical Phase 2 source references
scripts/                  guarded research CLI and local validation
results/                  saved aggregate metrics, numeric histories and safe figures
docs/                     methodology, timeline, experiment logs and reproducibility
tests/                    invented fixtures and import/entrypoint safety checks
```

[Code provenance](docs/reproducibility/code_provenance.json) records exact private notebook references, zero-based cells, hashes and adaptations. Original algorithms/hyperparameters are retained; configurable paths and deferred imports remove notebook setup without claiming new experiments. Private executed notebooks and all original artifacts remain unchanged outside this repository. No dataset, weight, case prediction or private notebook output is bundled.

## Safe local validation

```powershell
python -B -m pytest -q -p no:cacheprovider
python -B scripts/validate_repository.py
python -B scripts/train_research.py --help
```

See [actual validation results](docs/reproducibility/PHASE3_VALIDATION.md) and [dependency evidence](requirements/README.md). Recorded training versions are not a tested dependency lock. Optional ML packages are absent from the current local environment; framework-dependent tests are explicitly skipped. No dependency installation, fitting, model loading or reserved-test inference was performed during Phase 3.

## Completed work and limitations

Saved evidence covers image baselines/ablations/error analysis/selection/Grad-CAM/test, SMS comparison/explanations/test, and synthetic-conversation freeze/six validation runs/T11 robustness/T12 selection/T13 test. Phase 3 extracts genuine reusable modules, documents lineage and adds safe validation; it does not rerun those experiments. Full [timeline](docs/research_timeline.md), [experiment ledger](docs/experiment_logs/) and [reproduction order/blockers](docs/reproducibility/reproduction.md) are available.

Synthetic labels, heuristic groups, missing prompt/scenario provenance and source/identity relationships limit scientific claims. Supervisor review is outstanding. The selected image graph's augmentation training flags require runtime review; Grad-CAM reconstruction is exploratory. The exact uploaded reviewed-fixed SMS trainer is missing, so its notebook reference cannot certify identical reproduction. Historical manifest paths and incomplete dependencies remain practical reproduction gaps. No real dating-platform test, paired-case dataset, calibrated multimodal fusion or external account-level validity is established.

## Architecture and next phases

Planned flow: authorized input -> independent image/conversation adapters -> separate scores, versions, limitations and explanations -> FastAPI -> bounded MCP tools/agent -> user-triggered UI/extension. **T14 selected-conversation explanations remain pending**; existing SMS explanation code does not complete that task. T15 adapters/API and T16 tools/agent/extension are pending. Later multimodal research requires lawful paired cases, group-aware case labels, validation-only calibration and a new independent evaluation plan. No placeholder feature is described as completed. See [architecture/roadmap](docs/architecture/).

This is a local technical publication candidate. [Publication review](docs/PUBLICATION_REVIEW.md) and ownership/institutional approval remain required before public release; no license is invented. Only the repository folder should be considered for upload. No Git initialization, commit or push was performed.
