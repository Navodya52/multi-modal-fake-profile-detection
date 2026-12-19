# Dependency evidence — recorded is not tested

- checks.txt pins the locally available pytest version; Python 3.12.0 is the current inspection/test interpreter.
- image-recorded.txt captures versions declared by image run configs and relevant audit records; matplotlib version unknown.
- text-classical-recorded.txt captures the revised conversation records; joblib version unknown.
- text-transformer-recorded.txt records later notebook pins transformers 4.48.3 / accelerate 1.3.0. Torch/datasets versions for the selected later conversation runs are not established.
- image-diagnostics-recorded.txt records Task 05C's separate NumPy/pandas/OpenCV/SciPy versions. It is not a verified joint image-training lock.

Recorded research Python is 3.13.18 in relevant manifests, not the current interpreter. The SMS notebook cell 22 reports torch 2.14.1+cu130 and transformers 5.24.1 during an earlier diagnostic, whereas later SMS explanation cells explicitly install transformers 4.48.3 and accelerate 1.3.0. These observations are not a single verified selected-run environment; the original reviewed-fixed SMS trainer/environment record is missing. Do not silently choose one version as authoritative. GPU diagnostic: Tesla T4, from saved notebook output; no GPU is verified here.

Unpinned names deliberately mark unknown versions. These files are not a fully solved, tested or universally compatible lock. No network package lookup/installation, dependency solving or framework import was performed in Phase 3. Local availability is recorded in docs/reproducibility/local_environment.json; actual tests/skips are in docs/reproducibility/PHASE3_VALIDATION.md. Resolve missing versions from original trusted environments before attempting authorized reproduction. Never infer compatibility from matching version strings alone.
