# Reproducibility and access

This public staging folder intentionally contains no datasets, fitted models, record-level predictions or executed outputs. Private artifact references are relative to the sibling private workspace; hashes identify the preserved files. The private FILE_MAPPING and registries retain full lineage. Historical run bundles retain relative internal paths; original absolute path strings remain unchanged privately. Portable handoff locations are listed in configs/private_artifacts.json.

Recorded versions include Python 3.13.18, scikit-learn 1.6.1, pandas 2.2.3, NumPy 2.4.6, TensorFlow 2.21.0, transformers 4.48.3 and accelerate 1.3.0, where declared by individual runs. These are evidence records, not a verified combined dependency lock. Image and transformer environments may need separate dependency sets. No full environment lock or GPU parity is established. The handoff used standard-library Python only and did not install dependencies, import research scripts or load any model.

Source notebooks are historical references with outputs, rich metadata and identified sensitive/setup cells removed. Portable path placeholders require local configuration before reuse. They are not guaranteed Run-All notebooks. Historical scripts can train models and write research outputs; inspect before any separately authorized run. Do not execute them against the frozen handoff.

Only aggregate saved metrics were exported. No reserved-test inference or model fitting was performed. Original dataset rights, consent/provenance, code ownership and publication permissions must be resolved before any public upload. No license is invented or granted here.
