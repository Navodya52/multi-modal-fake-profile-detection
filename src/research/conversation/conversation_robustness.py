"""T11: development-only robustness for the researcher-frozen conversation corpus pending supervisor review.
Never reads test.csv or unified.csv. No final model selection or threshold tuning.
"""
import argparse
import hashlib
import json
import platform
from datetime import datetime, timezone
from pathlib import Path
import numpy as np
import pandas as pd
import sklearn
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler, OneHotEncoder
from sklearn.metrics import (accuracy_score, f1_score, recall_score,
                             roc_auc_score, average_precision_score, confusion_matrix)

SEED = 42
PROVIDERS = ['ChatGPT', 'Claude', 'DeepSeek', 'Gemini']
KINDS = ('behavior', 'tfidf', 'distilbert')
VARIANTS = ('full', 'balanced')
DEV_FILES = ('train.csv', 'validation.csv', 'train_provider_balanced_approx.csv',
             'behavioral_features.csv', 'review.csv', 'dataset_decision.json')

def require(condition, message):
    if not condition:
        raise ValueError(message)

def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()

def read_json(path):
    return json.loads(path.read_text(encoding='utf-8'))

def read_csv(path):
    return pd.read_csv(path, keep_default_na=False, dtype={'id': str, 'conversation_id': str, 'group_id': str})

def check_split(d, name):
    cols = {'id','conversation_id','group_id','generator','label','text','turn_count','split'}
    require(cols <= set(d.columns), f'{name}: missing required columns')
    require(len(d)>0 and d.id.is_unique and d.id.eq(d.conversation_id).all(), f'{name}: invalid IDs')
    require(d.id.str.len().gt(0).all() and d.group_id.str.len().gt(0).all(), f'{name}: empty ID/group')
    require(set(d.label) == {0,1}, f'{name}: both binary labels required')
    require(set(d.generator)<=set(PROVIDERS), f'{name}: unexpected generator')
    require(d.text.str.strip().str.len().gt(0).all(), f'{name}: empty text')
    require(not d.text.str.contains('Dataset Summary', case=False).any(), f'{name}: summary marker found')

def load_inputs(root):
    frozen = root/'prepared_v3'
    manifest = read_json(frozen/'manifest.json')
    require(manifest.get('status')=='researcher_frozen_pending_supervisor_review', 'Revised T08E: researcher-frozen manifest required')
    for name in DEV_FILES:
        require(sha(frozen/name)==manifest['hashes'][name], f'Hash mismatch: {name}')
    decision = read_json(frozen/'dataset_decision.json')
    require(decision.get('status')=='researcher_frozen_pending_supervisor_review'
            and decision.get('supervisor_approval_recorded') is False
            and decision.get('review_policy')=='retain_original_labels' and decision.get('length_policy')=='retain',
            'Researcher decision record mismatch')
    tr, va, bal = [read_csv(frozen/n) for n in DEV_FILES[:3]]
    for d,n in [(tr,'train'),(va,'validation'),(bal,'balanced')]:
        check_split(d,n)
        require(set(d.split)==({'validation'} if n=='validation' else {'train'}),f'{n}: split mismatch')
    require(set(tr.id).isdisjoint(va.id) and set(tr.group_id).isdisjoint(va.group_id),'Development leakage')
    require(set(bal.id)<=set(tr.id),'Balanced subset is not training-only')
    cols=['id','group_id','generator','label','text','turn_count']
    origin=tr[cols].set_index('id').loc[bal.id]
    require(origin.equals(bal[cols].set_index('id')), 'Balanced subset differs from original rows')
    dev=pd.concat([tr,va],ignore_index=True)
    require(set(dev.generator)==set(PROVIDERS),'Four generators required')
    require(dev.groupby('group_id').label.nunique().max()==1,'Conflicting group labels')
    require((len(tr),len(va),len(bal))==(856,173,710),'Unexpected frozen split counts; request revised protocol')
    require(bal.groupby(['generator','label']).size().unstack(fill_value=0).apply(
        lambda x:x[0]==x[1],axis=1).all(),'Balanced subset is not class-balanced per generator')
    # The feature file includes all rows. Retain ONLY development IDs and never evaluate test IDs.
    features=read_csv(frozen/'behavioral_features.csv').set_index('conversation_id')
    require(features.index.is_unique and len(features.columns)==21,'Unexpected feature schema')
    require(set(dev.id)<=set(features.index),'Missing development features')
    features=features.loc[dev.id].apply(pd.to_numeric,errors='raise')
    require(np.isfinite(features.to_numpy()).all(),'Nonfinite features')
    review=read_csv(frozen/'review.csv')
    require('conversation_id' in review,'Review schema mismatch')
    flags=set(review.conversation_id)
    return tr,va,bal,features,flags,sha(frozen/'manifest.json')

def metric(y,p):
    y=np.asarray(y,dtype=int); p=np.asarray(p,dtype=float)
    require(len(y)>0 and len(y)==len(p) and np.isfinite(p).all()
            and ((0<=p)&(p<=1)).all(), 'Invalid prediction data')
    pred=(p>=0.5).astype(int)
    tn,fp,fn,tp=confusion_matrix(y,pred,labels=[0,1]).ravel()
    both=len(set(y))==2
    return dict(n=int(len(y)),genuine=int((y==0).sum()),scam=int((y==1).sum()),
                accuracy=float(accuracy_score(y,pred)),
                macro_f1=float(f1_score(y,pred,labels=[0,1],average='macro',zero_division=0)) if both else None,
                scam_recall=float(recall_score(y,pred,zero_division=0)) if (y==1).any() else None,
                roc_auc=float(roc_auc_score(y,p)) if both else None,
                average_precision=float(average_precision_score(y,p)) if both else None,
                tn=int(tn),fp=int(fp),fn=int(fn),tp=int(tp))

def fit_score(train,val,features,kind):
    require(set(train.label)=={0,1},f'{kind}: training must have both classes')
    require(set(train.id).isdisjoint(val.id) and set(train.group_id).isdisjoint(val.group_id),'Fit/evaluation group overlap')
    lr=LogisticRegression(max_iter=2000,class_weight='balanced',random_state=SEED)
    if kind=='tfidf':
        model=make_pipeline(TfidfVectorizer(ngram_range=(1,2),min_df=2,sublinear_tf=True),lr)
        x,xv=train.text,val.text
    elif kind=='provider_only':
        model=make_pipeline(OneHotEncoder(handle_unknown='ignore'),lr)
        x,xv=train[['generator']],val[['generator']]
    else:
        cols=list(features.columns)
        if kind=='structure_only':
            cols=['message_count','avg_message_length_chars','word_count','character_count','question_count','exclamation_count']
        elif kind!='behavior':
            raise ValueError(f'Unknown model: {kind}')
        model=make_pipeline(StandardScaler(),lr)
        x,xv=features.loc[train.id,cols],features.loc[val.id,cols]
    model.fit(x,train.label)
    return model.predict_proba(xv)[:,1]

def prior_predictions(root,va,manifest_sha):
    """Compare six existing validation runs, never infer on test."""
    rows=[]; preds=[]
    for kind in KINDS:
        for variant in VARIANTS:
            path=root/'conversation_runs'/kind/variant
            meta=read_json(path/'metrics.json')
            require(meta.get('manifest_sha')==manifest_sha and meta.get('model')==kind
                    and meta.get('variant')==variant and meta.get('threshold')==0.5
                    and meta.get('validation_rows')==len(va)
                    and meta.get('train_rows')==(856 if variant=='full' else 710),
                    f'Invalid run metadata: {kind}/{variant}')
            p=read_csv(path/'validation_predictions.csv')
            require(p.id.is_unique and set(p.id)==set(va.id),f'Validation IDs mismatch: {kind}/{variant}')
            p=p.set_index('id').loc[va.id]
            require(np.array_equal(p.label.to_numpy(),va.label.to_numpy()),'Validation label mismatch')
            probs=pd.to_numeric(p.probability,errors='raise').to_numpy()
            require(np.array_equal(p.prediction.to_numpy(),(probs>=.5).astype(int)),'Threshold mismatch')
            overall=metric(va.label,probs)
            for k in ('accuracy','macro_f1','scam_recall','roc_auc','average_precision'):
                require(np.isclose(overall[k],meta[k]),f'Metric mismatch: {kind}/{variant}/{k}')
            for gen in ['ALL']+PROVIDERS:
                mask=np.full(len(va),True) if gen=='ALL' else va.generator.eq(gen).to_numpy()
                require(mask.any(),f'Absent validation provider: {gen}')
                rows.append(dict(model=kind,variant=variant,generator=gen,**metric(va.label.to_numpy()[mask],probs[mask])))
    return rows

def cross_generator(tr,va,features):
    # Held-out providers evaluated on development rows ONLY; groups touching held-out provider cannot train.
    dev=pd.concat([tr,va],ignore_index=True)
    rows=[]
    for gen in PROVIDERS:
        eval_rows=dev[dev.generator==gen]
        blocked=set(eval_rows.group_id)
        fit=dev[(dev.generator!=gen)&(~dev.group_id.isin(blocked))]
        for model in ('behavior','tfidf'):
            p=fit_score(fit,eval_rows,features,model)
            rows.append(dict(held_out_generator=gen,model=model,train_n=len(fit),
                             excluded_other_provider_rows=int(((dev.generator!=gen)&dev.group_id.isin(blocked)).sum()),
                             train_groups=fit.group_id.nunique(),eval_groups=eval_rows.group_id.nunique(),
                             **metric(eval_rows.label,p)))
    return rows

def ambiguity(tr,va,features,flags):
    # The previous freeze review.csv contains AI-assisted candidate flags, not human-confirmed errors.
    # Remove entire flagged groups for sensitivity only. Do not change any label.
    dev=pd.concat([tr,va],ignore_index=True)
    groups=set(dev.loc[dev.id.isin(flags),'group_id'])
    fit_clean=tr[~tr.group_id.isin(groups)]
    val_clean=va[~va.group_id.isin(groups)]
    require(len(val_clean)>0,'No unflagged validation rows')
    results=[]
    for model in ('behavior','tfidf'):
        for variant,fit in [('all_training',tr),('exclude_candidate_groups',fit_clean)]:
            p=fit_score(fit,va,features,model)
            for subset,mask in [('all_validation',np.ones(len(va),dtype=bool)),
                                ('exclude_candidate_groups',~va.group_id.isin(groups).to_numpy())]:
                results.append(dict(model=model,training_policy=variant,evaluation_subset=subset,
                    train_n=len(fit),dev_candidate_ids=int(dev.id.isin(flags).sum()),
                    train_excluded_rows=len(tr)-len(fit_clean),validation_excluded_rows=len(va)-len(val_clean),
                    **metric(va.label.to_numpy()[mask],p[mask])))
    return results

def sample_groups(train,balanced,seed):
    """Sample full training by whole group and target balanced subset class counts.
    Exact counts where possible for homogeneous groups of size one/two; report actual.
    """
    rng=np.random.default_rng(seed)
    picks=[]
    for label,target in balanced.label.value_counts().sort_index().items():
        counts=train[train.label==label].groupby('group_id').size()
        order=rng.permutation(counts.index.to_numpy())
        taken=0
        for group in order:
            n=int(counts.loc[group])
            if taken+n<=target:
                picks.append(group); taken+=n
            if taken==target: break
        require(taken==target, f'Unable to exact-match class counts for seed {seed}, class {label}')
    return train[train.group_id.isin(picks)]

def shortcuts(tr,va,bal,features):
    rows=[]
    for kind in ('provider_only','structure_only'):
        for variant,fit in [('full',tr),('provider_balanced',bal)]:
            p=fit_score(fit,va,features,kind)
            rows.append(dict(model=kind,variant=variant,sample_seed=None,train_n=len(fit),
                             train_genuine=int((fit.label==0).sum()),train_scam=int((fit.label==1).sum()),
                             **metric(va.label,p)))
    for model in ('behavior','tfidf'):
        subsets=[('full',None,tr),('provider_balanced',None,bal)]
        subsets += [('size_matched_unbalanced',seed,sample_groups(tr,bal,seed)) for seed in (42,43,44)]
        for variant,seed,fit in subsets:
            p=fit_score(fit,va,features,model)
            rows.append(dict(model=model,variant=variant,sample_seed=seed,train_n=len(fit),
                             train_genuine=int((fit.label==0).sum()),train_scam=int((fit.label==1).sum()),
                             **metric(va.label,p)))
    return rows

def run(root):
    tr,va,bal,features,flags,digest=load_inputs(root)
    prior=prior_predictions(root,va,digest)
    stamp=datetime.now(timezone.utc).strftime('%Y%m%dT%H%M%S%fZ')
    out=root/'conversation_robustness'/stamp
    out.mkdir(parents=True,exist_ok=False)
    results={
        'validation_by_generator.csv': prior,
        'T11A_leave_one_generator_out.csv': cross_generator(tr,va,features),
        'T11B_candidate_sensitivity.csv': ambiguity(tr,va,features,flags),
        'T11C_shortcut_controls.csv': shortcuts(tr,va,bal,features),
    }
    for name,rows in results.items():
        pd.DataFrame(rows).to_csv(out/name,index=False)
    manifest=dict(stage='T11',status='complete',created_utc=stamp,source_manifest_sha=digest,
                  seed=SEED,python=platform.python_version(),sklearn=sklearn.__version__,
                  pandas=pd.__version__,numpy=np.__version__,test_inference=False,
                  scope='development only; feature-file rows restricted to train and validation IDs',
                  limits=['Synthetic data; generator holdout is not real-world testing.',
                          'T11A refits behavioral/TF-IDF baselines only on other generators in development.',
                          'T11B flags are AI-assisted proposed candidates; not revised ground truth.',
                          'T11C controls are diagnostic; no claims of causal shortcut detection.',
                          'No threshold tuning, no final selection, no test evaluation.'],
                  hashes={name:sha(out/name) for name in results})
    (out/'run_manifest.json').write_text(json.dumps(manifest,indent=2),encoding='utf-8')
    print('T11 complete:',out)
    for name,rows in results.items(): print(name,len(rows),'rows')
    return out

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('root',type=Path)
    args=p.parse_args()
    run(args.root)
