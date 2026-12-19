"""Extracted historical algorithm; callable only, with optional imports deferred.
See docs/reproducibility/code_provenance.json. No model is run at import.
"""

def run_training(prepared_dir, runs_dir, kind):
    from pathlib import Path
    import json, hashlib, sys, platform, re, collections
    import pandas as pd, numpy as np, joblib, sklearn
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.linear_model import LogisticRegression
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    from sklearn.metrics import accuracy_score, f1_score, recall_score, roc_auc_score, average_precision_score, confusion_matrix
    if kind not in ('behavior', 'tfidf', 'distilbert'):
        raise ValueError('Choose behavior, tfidf or distilbert')
    OUT=Path(prepared_dir)
    RUNS=Path(runs_dir)
    STATUS='researcher_frozen_pending_supervisor_review'
    SEED=42
    def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

    def load(n): return pd.read_csv(OUT/n,keep_default_na=False)

    def norm(s): return re.sub(r'\W+',' ',s.lower()).strip()

    def parse(s):
        if '|' in s:
            ms=[re.fullmatch(r'\s*([^:]+):\s*(.+)',t.strip(),re.S) for t in s.split('|')]
            if not all(ms): raise ValueError('pipe format')
            pairs=[(m[1].strip(),m[2].strip()) for m in ms]
        else:
            first=re.match(r'\s*([A-Za-z][\w ]{0,25}):',s)
            if not first: raise ValueError('first speaker')
            x=first[1]
            others=[v for v in re.findall(r'(?<!\w)([A-Z][a-zA-Z0-9]*(?: [AB])?):\s*',s) if v!=x]
            if not others: raise ValueError('second speaker')
            y=collections.Counter(others).most_common(1)[0][0]
            ms=list(re.finditer(r'(?<!\w)('+re.escape(x)+'|'+re.escape(y)+r'):\s*',s))
            pairs=[(m[1],s[m.end():ms[i+1].start() if i+1<len(ms) else len(s)].strip()) for i,m in enumerate(ms)]
        aliases={'Person A':'A','UserA':'A','Person B':'B','UserB':'B'}
        pairs=[(aliases.get(k,k),v) for k,v in pairs]
        names=list(dict.fromkeys(k for k,v in pairs))
        if len(names)!=2 or any(not v for k,v in pairs): raise ValueError('speaker count')
        return [('A' if k==names[0] else 'B',v) for k,v in pairs]

    def verify():
        m=json.loads((OUT/'manifest.json').read_text())
        assert m['status']==STATUS, 'Run revised T08E first; do not mix protocols'
        decision=json.loads((OUT/'dataset_decision.json').read_text())
        assert decision['status']==STATUS and decision['supervisor_approval_recorded'] is False and decision['review_policy']=='retain_original_labels' and decision['length_policy']=='retain'
        for k,h in m['hashes'].items(): assert sha(OUT/k)==h,k

    def metrics(y,p):
        pred=(p>=.5).astype(int)
        return dict(accuracy=accuracy_score(y,pred),macro_f1=f1_score(y,pred,average='macro'),scam_recall=recall_score(y,pred),roc_auc=roc_auc_score(y,p),average_precision=average_precision_score(y,p),confusion=confusion_matrix(y,pred,labels=[0,1]).tolist())

    def run(kind):
        verify()
        val=load('validation.csv')
        f=load('behavioral_features.csv').set_index('conversation_id')
        assert len(f.columns)==21 and f.index.is_unique and np.isfinite(f.to_numpy()).all()
        for variant,name in [('full','train'),('balanced','train_provider_balanced_approx')]:
            tr=load(name+'.csv')
            dest=RUNS/kind/variant
            if dest.exists():
                meta_path=dest/'metrics.json'
                pred_path=dest/'validation_predictions.csv'
                model_path=dest/('model' if kind=='distilbert' else 'model.joblib')
                assert meta_path.is_file() and pred_path.is_file() and model_path.exists(), f'Partial run at {dest}; preserve and ask before proceeding'
                old=json.loads(meta_path.read_text())
                assert old.get('manifest_sha')==sha(OUT/'manifest.json') and old.get('model')==kind and old.get('variant')==variant, f'Existing run conflicts: {dest}'
                pred=pd.read_csv(pred_path)
                assert list(pred.id)==list(val.id) and np.array_equal(pred.label,val.label), 'Existing validation rows mismatch'
                scores=pred.probability.to_numpy()
                assert np.isfinite(scores).all() and ((scores>=0)&(scores<=1)).all() and np.array_equal(pred.prediction,(scores>=.5).astype(int)), 'Invalid existing scores'
                assert all(np.isclose(metrics(val.label,scores)[k], old[k]) for k in ['accuracy','macro_f1','scam_recall','roc_auc','average_precision']), 'Existing score/metric mismatch'
                print('Already complete:', kind, variant)
                continue
            dest.mkdir(parents=True)
            if kind=='behavior':
                model=make_pipeline(StandardScaler(),LogisticRegression(max_iter=2000,class_weight='balanced',random_state=SEED))
                x=f.loc[tr.id]; xv=f.loc[val.id]
            elif kind=='tfidf':
                model=make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True),LogisticRegression(max_iter=2000,class_weight='balanced',random_state=SEED))
                x=tr.text; xv=val.text
            else:
                p=train_transformer(tr,val,dest)
            if kind!='distilbert':
                model.fit(x,tr.label); p=model.predict_proba(xv)[:,1]
                joblib.dump(model,dest/'model.joblib')
            report=metrics(val.label,p)
            report.update(model=kind,variant=variant,train_rows=len(tr),validation_rows=len(val),threshold=.5,seed=SEED,dataset_status=STATUS,manifest_sha=sha(OUT/'manifest.json'))
            (dest/'metrics.json').write_text(json.dumps(report,indent=2))
            pd.DataFrame({'id':val.id,'label':val.label,'probability':p,'prediction':(p>=.5).astype(int)}).to_csv(dest/'validation_predictions.csv',index=False)
            print(report)

    def train_transformer(tr,val,dest):
        import torch
        from transformers import AutoTokenizer,AutoModelForSequenceClassification,Trainer,TrainingArguments,set_seed
        from datasets import Dataset
        assert torch.cuda.is_available(), 'Select GPU runtime'
        set_seed(SEED)
        tok=AutoTokenizer.from_pretrained('distilbert-base-uncased')
        def ds(d):
            return Dataset.from_dict({'text':d.text.tolist(),'labels':d.label.tolist()}).map(lambda b:tok(b['text'],truncation=True,max_length=512,padding='max_length'),batched=True,remove_columns=['text'])
        train,valid=ds(tr),ds(val)
        model=AutoModelForSequenceClassification.from_pretrained('distilbert-base-uncased',num_labels=2)
        args=TrainingArguments(output_dir=str(dest/'checkpoints'),eval_strategy='epoch',save_strategy='epoch',load_best_model_at_end=True,metric_for_best_model='eval_loss',greater_is_better=False,num_train_epochs=3,learning_rate=2e-5,per_device_train_batch_size=8,per_device_eval_batch_size=8,seed=SEED,data_seed=SEED,report_to='none',save_total_limit=1)
        trainer=Trainer(model=model,args=args,train_dataset=train,eval_dataset=valid)
        trainer.train(); trainer.save_model(str(dest/'model')); tok.save_pretrained(dest/'model')
        logits=trainer.predict(valid).predictions
        return torch.softmax(torch.tensor(logits),dim=1)[:,1].numpy()
    return run(kind)
