# Reproduction order, safeguards and limits

Nothing below was trained or inferred during Phase 3. Root commands below only run tests, syntax/publication checks or CLI help. Recorded training code is opt-in and must not target the frozen private handoff. A complete clean-environment reproduction is not certified.

## Safe checks available now

From the repository root:

```powershell
python -B -m pytest -q -p no:cacheprovider
python -B scripts/validate_repository.py
python -B scripts/train_research.py --help
```

Install dependencies only in a separately prepared environment after reviewing requirements/README.md. Do not run historical notebooks wholesale or infer on the already-consumed reserved tests.

## Obtain private artifacts

Request authorized access from the researcher/institution. No public links, credentials or bundled datasets/weights are provided. models/model_registry.json and configs/private_artifacts.json list safe relative private paths and hashes; data/schemas and class_distributions.csv describe expected records. Check SHA-256 before any later trusted model loading. This phase did not deserialize weights. Original face-data rights and complete generation/scenario provenance remain unresolved; supervisor review is still pending.

## Image execution order (historical)

1. Raw image source + relationship groups -> group-aware split notebook (Untitled8, cells in notebook coverage guide). Existing frozen split has 1,429/306/306; do not reassign it. The originally named raw ZIP/group CSV are unavailable, while exported images and mappings exist.
2. CNN sanity check -> CNN baseline (Untitled9, cell 6) -> ResNet50 baseline (Untitled10, cell 5). Extracted factories/baseline runner retain batch 32 and validation-loss checkpoints. Supply recorded sanity-gate metadata explicitly. No synthetic fixture test claims training reproduction.
3. Validation error analysis/gallery repair/Task 05C -> task 06 CNN ablations (batch 16) -> task 07 ResNet lighting/fine-tuning -> task 08 saved-validation ensemble. `training.image_ablations` retains the genuine original main routine; `src/research/` retains the historical diagnostics.
4. Validation selection -> locked lighting ResNet50 threshold 0.5 -> exploratory Grad-CAM -> saved final test/report. The test is already consumed; reuse its saved metrics only. `explainability.image` retains the original parity assertion, not a validated deployed adapter.

Root/output paths are configurable in extracted functions/CLI. **Manifest filepath values still contain historical absolute paths privately.** The original code verifies exact manifest/image hashes. Recreate the authorized legacy path environment to reproduce without altering frozen bytes, or design and document a separately validated in-memory path adapter later. Do not rewrite frozen CSVs to make a command appear portable. CNN baseline/ablation batch sizes differ. Selected graph augmentation flags require runtime review; that issue is not resolved here.

## Synthetic conversation execution order

T08 source audit -> provisional v2 features/group split -> T08E researcher freeze v3 -> T09A behavioral LR -> T09B TF-IDF LR -> T10 DistilBERT (full/balanced) -> T11 development robustness -> T12 explicit selection -> T13 saved held-out test. Preserve the original v3 manifests, labels and splits. The private freeze helper includes record-specific cleaning/review IDs and is intentionally not published. Frozen v3 is available privately, so development methods can be inspected without publishing those IDs.

`training.conversation.run_training(prepared_dir, runs_dir, kind)` takes explicit frozen-input and new-output roots. It retains train-only fitting, full/balanced variants, seed 42, original vectorizer/estimator parameters, max_length 512 and original DistilBERT training setup. Existing valid runs are checked/skipped by the original routine; partial/conflicting runs stop. If a future authorized training run is needed, use a new output tree and the explicit CLI --allow-training guard. No command granting training permission is run in Phase 3.

T11 script refits behavioral/TF-IDF on development generator holdouts and produces shortcut/sensitivity diagnostics. It is not a read-only report generator; do not execute it against the frozen handoff. T12/T13 source remains visible in the source-only history, but no CLI to rerun the consumed reserved test was added.

## SMS execution order and genuine blocker

SMS audit v2 -> T02 LR -> T03 DistilBERT -> T04 validation comparison -> T05 coefficients/word removal -> T06 saved reserved-test report. Available `training.sms_reference` is the genuine notebook training function. The executed SMS notebook invokes an externally uploaded `text_tasks_sms_reviewed_fixed.py` that is absent. Its exact fixes cannot be recovered or claimed from the notebook reference. Restore that script and selected-run environment record before claiming exact SMS reproduction. The retained reference is not a fabricated replacement.

SMS word-removal sensitivity uses at most the first 40 whitespace words but subtracts against the full original input score; truncation can confound that difference. Do not silently correct it and call the new method the old experiment. It is non-causal sensitivity, and does not establish selected-conversation T14 completion.

## Current validation boundary

Core scalar/parser/feature/group/explanation utilities and import/CLI guards are tested with invented fixtures. NumPy/pandas/scikit-learn/TensorFlow/PyTorch/transformers and plotting packages are absent locally. Full training, model deserialization, numerical inference parity and gradient computations remain untested. Requirements are recorded evidence, not an installed or verified solved environment. No dependency install, model fit, reserved-test evaluation, Git initialization or upload was performed.
