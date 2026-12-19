"""Validation-only exploratory image quality and error analysis."""
import argparse, hashlib, json, platform
from pathlib import Path
from datetime import datetime
import numpy as np
import pandas as pd
import cv2
from PIL import Image
from scipy.stats import mannwhitneyu
import scipy
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def require(ok,msg):
    if not ok: raise ValueError(msg)
def main():
    p=argparse.ArgumentParser(description=__doc__)
    for k in ('run','manifest','validation-root','output'): p.add_argument('--'+k,type=Path,required=True)
    a=p.parse_args(); root=a.validation_root.resolve(); pred=a.run/'merged_validation_predictions.csv'
    m=pd.read_csv(a.manifest); d=pd.read_csv(pred); v=json.loads((a.run/'input_verification.json').read_text())
    require(v['passed'] and v['hashes']['manifest']==sha(a.manifest),'Manifest verification failed')
    require(root.name.lower()=='validation','Choose images/validation')
    require(len(m)==len(d)==306 and m.image_path.is_unique and d.image_path.is_unique and m.split.eq('validation').all(),'Invalid validation inputs')
    require(m.label.value_counts().to_dict()=={0:162,1:144},'Unexpected labels')
    z=m.merge(d,on='image_path',validate='one_to_one',suffixes=('_m','_d'))
    require(len(z)==306 and all(z[k+'_m'].eq(z[k+'_d']).all() for k in ('label','group_id')),'Prediction mismatch')
    for model in ('cnn','resnet'):
        require(d[model+'_p'].between(0,1).all() and d[model+'_pred'].eq((d[model+'_p']>=.5).astype(int)).all(),'Invalid predictions')
    out=a.output/datetime.now().strftime('%Y%m%d_%H%M%S_%f'); out.mkdir(parents=True); (out/'plots').mkdir()
    rows=[]; missing=[]
    for r in m.itertuples():
        try:
            path=(root/('Fake' if r.label else 'Real')/Path(r.image_path).name).resolve()
            require(path.is_relative_to(root) and sha(path)==r.sha256,'Image hash/path mismatch')
            with Image.open(path) as im: rgb=np.asarray(im.convert('RGB').resize((256,256),Image.Resampling.BILINEAR))
            gray=cv2.cvtColor(rgb,cv2.COLOR_RGB2GRAY); hist=np.bincount(gray.ravel(),minlength=256)/gray.size; h=hist[hist>0]
            rows.append(dict(image_path=r.image_path,brightness=float(gray.mean()),contrast=float(gray.std()),sharpness=float(cv2.Laplacian(gray,cv2.CV_64F).var()),entropy=float(-(h*np.log2(h)).sum()),edge_density=float((cv2.Canny(gray,100,200)>0).mean()),red_mean=float(rgb[:,:,0].mean()),green_mean=float(rgb[:,:,1].mean()),blue_mean=float(rgb[:,:,2].mean())))
        except Exception as e: missing.append(dict(image_path=r.image_path,reason=str(e)))
    pd.DataFrame(missing,columns=['image_path','reason']).to_csv(out/'missing_images.csv',index=False)
    require(not missing,f'Image verification failed: {out}/missing_images.csv')
    f=pd.DataFrame(rows); features=list(f.columns[1:]); d=d.merge(f,on='image_path',validate='one_to_one'); d['difficulty']=d.image_path.map(lambda x:Path(x).name).str.extract(r'^(easy|mid|hard)_')[0]; d['pattern']=d.image_path.map(lambda x:Path(x).name).str.extract(r'_([01]{4})\.[^.]+$',expand=False)
    d['category']=np.select([d.cnn_pred.eq(d.label)&d.resnet_pred.eq(d.label),d.cnn_pred.ne(d.label)&d.resnet_pred.ne(d.label),d.cnn_pred.eq(d.label)],['Both_Correct','Both_Wrong','CNN_Only_Correct'],default='ResNet50_Only_Correct')
    d.to_csv(out/'image_quality_features.csv',index=False)
    stats=[]; uncertainty=[]; subgroup=[]
    for model in ('cnn','resnet'):
        wrong=d[model+'_pred'].ne(d.label); margin=(d[model+'_p']-.5).abs()
        for name,mask in [('all',pd.Series(True,index=d.index)),('real',d.label.eq(0)),('fake',d.label.eq(1))]:
            for feat in features:
                x=d.loc[mask&wrong,feat]; y=d.loc[mask&~wrong,feat]
                u,pval=mannwhitneyu(x,y,alternative='two-sided') if len(x) and len(y) else (np.nan,np.nan)
                stats.append(dict(model=model,stratum=name,feature=feat,n_wrong=len(x),n_correct=len(y),wrong_median=x.median(),correct_median=y.median(),wrong_mean=x.mean(),correct_mean=y.mean(),rank_biserial=2*u/(len(x)*len(y))-1 if len(x) and len(y) else np.nan,p_exploratory=pval))
            for lo,hi in [(0,.1),(.1,.2),(.2,.5)]:
                sel=mask&margin.ge(lo)&(margin.lt(hi) if hi<.5 else margin.le(hi)); uncertainty.append(dict(model=model,stratum=name,margin_low=lo,margin_high=hi,n=int(sel.sum()),errors=int((sel&wrong).sum()),error_rate=wrong[sel].mean()))
        for name,mask in [(k,d.label.eq(1)&d.difficulty.eq(k)) for k in ('easy','mid','hard')]+[(f'Region_{i+1}',d.label.eq(1)&d.pattern.str[i].eq('1')) for i in range(4)]:
            subgroup.append(dict(model=model,category=name,n=int(mask.sum()),detected=int((mask&~wrong).sum()),recall=(~wrong[mask]).mean()))
        fig,axes=plt.subplots(2,4,figsize=(13,7))
        for ax,feat in zip(axes.flat,features):
            ax.boxplot([d.loc[~wrong,feat],d.loc[wrong,feat]],labels=['Correct','Wrong']); ax.set_title(feat)
        fig.suptitle(model+' | validation image characteristics'); fig.tight_layout(); fig.savefig(out/'plots'/f'{model}_quality.png',dpi=150); plt.close(fig)
    s=pd.DataFrame(stats); valid=s.p_exploratory.notna(); pv=s.loc[valid,'p_exploratory'].to_numpy(); order=np.argsort(pv); adjusted=np.empty(len(pv)); adjusted[order]=np.minimum(1,np.maximum.accumulate(pv[order]*(len(pv)-np.arange(len(pv))))); s.loc[valid,'p_holm_exploratory']=adjusted
    s.to_csv(out/'error_feature_comparison.csv',index=False); s.to_csv(out/'statistical_analysis.csv',index=False)
    pd.DataFrame(uncertainty).to_csv(out/'uncertainty_analysis.csv',index=False); pd.DataFrame(subgroup).to_csv(out/'manipulation_analysis.csv',index=False)
    counts=d.category.value_counts().reindex(['Both_Correct','Both_Wrong','CNN_Only_Correct','ResNet50_Only_Correct'],fill_value=0); counts.rename('count').to_csv(out/'model_disagreement_analysis.csv'); d.groupby('category')[features].median().to_csv(out/'disagreement_feature_medians.csv')
    counts.plot.bar(rot=20); plt.ylabel('Validation images'); plt.tight_layout(); plt.savefig(out/'plots'/'disagreement.png',dpi=150); plt.close()
    summary=dict(status='complete',n=len(d),class_counts=d.label.value_counts().to_dict(),manifest_sha256=sha(a.manifest),predictions_sha256=sha(pred),source_run=str(a.run),manual_review='not performed by this task',split='validation',versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,opencv=cv2.__version__,scipy=scipy.__version__),disagreement=counts.to_dict(),accuracy={k:float(d[k+'_pred'].eq(d.label).mean()) for k in ('cnn','resnet')},limitations='Exploratory associations only; related images may violate independence of rank tests. Holm correction does not address dependence between images. Scores are not calibrated confidence. No causal or anatomical localization claims.')
    (out/'analysis_summary.json').write_text(json.dumps(summary,indent=2)); (out/'analysis_report.md').write_text('# Task 05C: validation-only analysis\n\n'+ '\n'.join(f'- {k}: {v}' for k,v in summary.items())+'\n\n## Largest observed rank effects (descriptive)\n'+s.assign(abs_effect=s.rank_biserial.abs()).sort_values('abs_effect',ascending=False).head(10).to_string(index=False)+'\n\nPositive rank effect means higher feature values among errors. Review class-specific results and sample sizes. No manual observations were generated.\n')
    print('COMPLETE:',out)
if __name__=='__main__': main()
