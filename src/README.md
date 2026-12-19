# Reusable research code and historical references

- preprocessing/conversation.py: original parser/normalizer and 21-feature computation, detached from record I/O.
- preprocessing/image.py: original JPEG/dataset/CNN/compile helpers with lazy TensorFlow imports.
- preprocessing/split_validation.py: original separation assertions as portable validators; no split creation or changes.
- training/conversation.py: original full/balanced behavioral LR, TF-IDF LR and DistilBERT run routines with configurable input/output locations.
- training/image_baselines.py: original batch-32 CNN/ResNet baseline routines; explicit recorded sanity-gate path.
- training/image_ablations.py: original tasks 06/07/08, preserving batch-16 ablations and ensemble behavior.
- training/sms_reference.py: genuine historical notebook function; not the unavailable uploaded reviewed-fixed trainer.
- evaluation/classification.py: original sklearn report routine behind lazy imports; evaluation/validation.py provides scalar threshold/count integrity utilities.
- explainability/text.py: existing SMS coefficient and first-40-word removal computations; no new conversation T14 claim.
- explainability/image.py: existing Grad-CAM per-example tensor operations and reconstruction assertion; not a deployed adapter.

All modular optional ML imports are deferred until functions are explicitly called. Guarded CLI: ../scripts/train_research.py, requiring --allow-training. None of the training, inference or explanation gradient functions was run in Phase 3. Full original algorithms, notebook/cell hashes and exact adaptations are recorded in ../docs/reproducibility/code_provenance.json.

research/ retains the four Phase 2 historical source files unchanged. Those files retain eager optional imports and older script conventions; use the new modules for import-safe reuse. No FastAPI, MCP, agent, browser extension or fusion feature was fabricated. Do not run research scripts against frozen artifacts without a separate reproduction plan.
