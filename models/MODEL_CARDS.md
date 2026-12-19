# Model cards

## Selected image model: ResNet50 lighting

Task: binary face-image Real=0/Fake=1 classification; not account identity or fraud verification. Run 07 / 20261210_054911_614800 / resnet_lighting. Input: JPEG RGB resized to 224x224; the serialized graph includes ResNet50 preprocessing. Frozen ImageNet backbone, dropout 0.3, sigmoid head; lighting augmentation, batch 16, Adam 1e-4, at most 25 head epochs, validation-loss checkpoint and patience 5, seed 42. Selection uses validation macro-F1, threshold 0.5. Validation accuracy/macro-F1: 68.30%/68.26%. Test: 58.82%/58.68%, Fake recall 56.25%, AUC 0.6361454 on 306 records. Confusion [[99,63],[63,81]].

Serialized RandomBrightness/RandomContrast inbound calls contain training=true. Runtime behavior and deployment determinism have not been tested. Grad-CAM reconstruction includes a parity assertion; it does not prove causal localization. Unknown identity/source relationships, missing licensing/provenance, one seed, and batch-size confounds constrain conclusions. Do not silently remove augmentation or reuse the consumed test to improve selection.

## Selected synthetic conversation model: TF-IDF/full

Task: classify full synthetic dialogue as Genuine=0/Romance_Scam=1. TF-IDF word ngrams (1,2), min_df=2, sublinear_tf=true; LogisticRegression(max_iter=2000,class_weight=balanced,random_state=42). Full training uses 856 rows; approximately provider-balanced comparison uses 710 training-only rows. Pipeline stores fitted vectorizer and estimator together; no binary was loaded to inspect internals. Validation accuracy/macro-F1 99.4220%/99.4219%; test 99.4152%/99.4149%, scam recall 100%, AUC 0.9995895, confusion [[83,1],[0,87]], N=171. Selection threshold 0.5.

DistilBERT balanced scored 100% on internal validation; TF-IDF/full was explicitly selected with cost and generator-transfer rationale. Generator holdout covers behavioral/TF-IDF refits, not DistilBERT. Synthetic labels, missing prompt/scenario provenance, heuristic grouping and provider/structure artifacts prevent real-world claims. Researcher freeze is pending supervisor review. T14 explanations for this selected conversation pipeline are not established by the available evidence.

## Selected auxiliary SMS model: DistilBERT

Task: SMS ham=0/spam=1 benchmark, not romance conversations. Separate validation selection; threshold 0.5. Saved test accuracy 99.0463%, macro-F1 97.4754%, spam recall 92.5%, AUC 0.9947057, confusion [[653,1],[6,74]], N=734. Tokenizer/config/weight hashes and private relative paths are recorded in model_registry.json. The notebook contains a training reference, but the uploaded reviewed-fixed trainer and exact selected-run environment are missing. A logged diagnostic environment differs from later pinned explainability code; do not declare a verified single environment.

## Other comparison artifacts

Behavioral LR uses StandardScaler then balanced LogisticRegression with the same seed/max_iter and 21 ordered features. Conversation DistilBERT full/balanced uses distilbert-base-uncased, max_length=512, padding=max_length, 3 epochs, learning rate 2e-5, batches 8 and best eval-loss selection as represented by the revised source. These are comparison models, not the final selected conversation artifact. No multimodal model card or fusion result exists. All weights/checkpoints and fitted preprocessing remain private. Exact selected hashes: model_registry.json.
