"""Extracted historical algorithm; callable only, with optional imports deferred.
See docs/reproducibility/code_provenance.json. No model is run at import.
"""

def run_sms_reference(task, audit_dir, out):
    from pathlib import Path
    import hashlib, json
    import numpy as np, pandas as pd
    import matplotlib.pyplot as plt
    from sklearn.metrics import classification_report, roc_auc_score, average_precision_score, ConfusionMatrixDisplay
    if task not in ('T02','T03'):
        raise ValueError('Choose T02 or T03')
    def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()

    def train(task, audit_dir, out):
        meta = json.loads((audit_dir / "audit.json").read_text())
        pending = meta.get("unreviewed_label_leakage_candidates", meta["label_leakage_candidates"])
        assert pending == 0, "Review all pending label-like text before training"

        for split_name in ["train", "validation"]:
            assert sha(audit_dir / f"{split_name}.csv") == meta["hashes"][split_name], "Audit split file changed"
        train_data, validation_data = [
            pd.read_csv(audit_dir / f"{split_name}.csv") for split_name in ["train", "validation"]
        ]
        assert not set(train_data.group_id) & set(validation_data.group_id), "Group leakage detected"

        out.mkdir(parents=True, exist_ok=False)
        if task == "T02":
            from sklearn.pipeline import Pipeline
            from sklearn.feature_extraction.text import TfidfVectorizer
            from sklearn.linear_model import LogisticRegression
            import joblib

            model = Pipeline([
                ("tfidf", TfidfVectorizer(ngram_range=(1, 2), min_df=2, sublinear_tf=True)),
                ("lr", LogisticRegression(max_iter=2000, class_weight="balanced", random_state=42)),
            ])
            model.fit(train_data.text, train_data.label)
            probabilities = model.predict_proba(validation_data.text)[:, 1]
            joblib.dump(model, out / "model.joblib")
            pd.DataFrame({
                "feature": model[0].get_feature_names_out(),
                "coefficient": model[1].coef_[0],
            }).sort_values("coefficient").to_csv(out / "coefficients.csv", index=False)
        else:
            import torch
            from transformers import AutoTokenizer, AutoModelForSequenceClassification, Trainer, TrainingArguments, set_seed

            assert torch.cuda.is_available(), "Enable GPU"
            set_seed(42)
            model_name = "distilbert-base-uncased"
            tokenizer = AutoTokenizer.from_pretrained(model_name)
            model = AutoModelForSequenceClassification.from_pretrained(model_name, num_labels=2)

            class TextDataset(torch.utils.data.Dataset):
                def __init__(self, frame):
                    self.encodings = tokenizer(
                        frame.text.tolist(), truncation=True, padding="max_length", max_length=512, return_tensors="pt"
                    )
                    self.labels = frame.label.tolist()

                def __len__(self):
                    return len(self.labels)

                def __getitem__(self, index):
                    return {
                        **{key: value[index] for key, value in self.encodings.items()},
                        "labels": torch.tensor(self.labels[index]),
                    }

            args = TrainingArguments(
                output_dir=str(out / "checkpoints"), num_train_epochs=3,
                per_device_train_batch_size=8, per_device_eval_batch_size=8,
                learning_rate=2e-5, eval_strategy="epoch", save_strategy="epoch",
                load_best_model_at_end=True, metric_for_best_model="eval_loss", report_to="none", seed=42,
            )
            trainer = Trainer(
                model=model, args=args,
                train_dataset=TextDataset(train_data), eval_dataset=TextDataset(validation_data),
            )
            trainer.train()
            logits = trainer.predict(TextDataset(validation_data)).predictions
            probabilities = torch.softmax(torch.tensor(logits), dim=1)[:, 1].numpy()
            trainer.save_model(str(out / "model"))
            tokenizer.save_pretrained(out / "model")
            pd.DataFrame(trainer.state.log_history).to_csv(out / "history.csv", index=False)
            truncation = {
                split_name: sum(len(tokenizer(text, truncation=False)["input_ids"]) > 512 for text in frame.text)
                for split_name, frame in [("train", train_data), ("validation", validation_data)]
            }
            (out / "truncation.json").write_text(json.dumps(truncation, indent=2))

        y_true = validation_data.label
        predictions = (probabilities >= 0.5).astype(int)
        metrics = classification_report(y_true, predictions, labels=[0, 1], output_dict=True, zero_division=0)
        metrics.update(
            roc_auc=roc_auc_score(y_true, probabilities),
            average_precision=average_precision_score(y_true, probabilities),
        )
        (out / "metrics.json").write_text(json.dumps(metrics, indent=2))
        validation_data[["id", "label", "generator", "group_id"]].assign(
            scam_score=probabilities, prediction=predictions
        ).to_csv(out / "predictions.csv", index=False)
        ConfusionMatrixDisplay.from_predictions(y_true, predictions)
        plt.savefig(out / "confusion.png")
        plt.close()
        (out / "audit_hash.json").write_text(json.dumps(meta["hashes"], indent=2))
        print(f"Training results saved to: {out}")
        print(json.dumps(metrics, indent=2))
    return train(task, Path(audit_dir), Path(out))
