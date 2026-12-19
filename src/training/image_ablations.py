"""Extracted historical algorithm; callable only, with optional imports deferred.
See docs/reproducibility/code_provenance.json. No model is run at import.
"""

def run_image_experiment(task, root, out, baseline):
    import argparse, json, hashlib, datetime
    from pathlib import Path
    import numpy as np, pandas as pd
    from sklearn.metrics import classification_report, roc_auc_score, average_precision_score, ConfusionMatrixDisplay
    import matplotlib.pyplot as plt
    if task not in ('06','07','08'):
        raise ValueError('Choose historical task 06, 07 or 08')
    def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()

    def save_eval(d,p,out):
     y=d.label.to_numpy(); pred=(p>=.5).astype(int)
     r=classification_report(y,pred,labels=[0,1],output_dict=True,zero_division=0)
     r.update(roc_auc=roc_auc_score(y,p),average_precision=average_precision_score(y,p))
     (out/'metrics.json').write_text(json.dumps(r,indent=2)); d[['image_path','label','group_id']].assign(fake_probability=p,prediction=pred).to_csv(out/'predictions.csv',index=False)
     ConfusionMatrixDisplay.from_predictions(y,pred,labels=[0,1]); plt.savefig(out/'confusion.png'); plt.close()
     return r

    def main(task,root,out,baseline):
     root=Path(root); out=Path(out); baseline=Path(baseline)
     files=[root/'train_split.csv',root/'validation_split.csv']; hashes={p.name:sha(p) for p in files}
     tr,va=map(pd.read_csv,files)
     assert len(tr)==1429 and len(va)==306
     assert hashes['validation_split.csv']=='867e3c7d755fb7e3f560631abff710b003fff1979c861db53b63cd46cf1f7a81','Validation manifest differs from Task 05C'
     for d,s in [(tr,'train'),(va,'validation')]:
      assert d.split.eq(s).all() and d.image_path.is_unique and set(d.label)=={0,1}
     for k in ['group_id','sha256','image_path']: assert not set(tr[k])&set(va[k])
     run=out/task/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'); run.mkdir(parents=True)
     (run/'manifest_hashes.json').write_text(json.dumps(hashes))
     if task=='08':
      b=pd.read_csv(baseline); rows=[]; probs={}
      for name,col in [('cnn_baseline','cnn_p'),('resnet_baseline','resnet_p')]:
       z=va.merge(b[['image_path','label','group_id',col]],on=['image_path','label','group_id'],validate='one_to_one'); assert len(z)==len(va) and z.image_path.equals(va.image_path); probs[name]=z[col].to_numpy()
      for t in ['06','07']:
       runs=sorted(p for p in (out/t).glob('*') if (p/'complete.json').exists()); assert runs, f'Finish task {t}'
       r=runs[-1]; assert json.loads((r/'manifest_hashes.json').read_text())==hashes
       for f in r.glob('*/predictions.csv'):
        z=va.merge(pd.read_csv(f),on=['image_path','label','group_id'],validate='one_to_one'); assert len(z)==len(va) and z.image_path.equals(va.image_path); probs[f.parent.name]=z.fake_probability.to_numpy()
      for name,p in list(probs.items()):
       assert np.isfinite(p).all() and ((p>=0)&(p<=1)).all()
       dest=run/name; dest.mkdir(); r=save_eval(va,p,dest); rows.append(dict(model=name,accuracy=r['accuracy'],macro_f1=r['macro avg']['f1-score'],fake_recall=r['1']['recall'],roc_auc=r['roc_auc']))
      a=max((r for r in rows if r['model'].startswith('cnn')),key=lambda r:r['macro_f1']); b=max((r for r in rows if r['model'].startswith('resnet')),key=lambda r:r['macro_f1']); dest=run/'equal_ensemble'; dest.mkdir(); r=save_eval(va,(probs[a['model']]+probs[b['model']])/2,dest); rows.append(dict(model='equal_ensemble',accuracy=r['accuracy'],macro_f1=r['macro avg']['f1-score'],fake_recall=r['1']['recall'],roc_auc=r['roc_auc']))
      table=pd.DataFrame(rows).sort_values('macro_f1',ascending=False); table.to_csv(run/'comparison.csv',index=False); table.set_index('model').macro_f1.plot.barh(); plt.tight_layout(); plt.savefig(run/'comparison.png'); plt.close(); print(table.to_string(index=False))
     else:
      import tensorflow as tf
      L=tf.keras.layers
      assert tf.config.list_physical_devices('GPU'),'Enable GPU runtime'
      for d in [tr,va]:
       for r in d.itertuples(): assert sha(Path(r.filepath))==r.sha256, f'Image mismatch: {r.filepath}'
      def ds(d,size,training):
       x=tf.data.Dataset.from_tensor_slices((d.filepath.astype(str).to_numpy(),d.label.to_numpy('float32')))
       if training: x=x.shuffle(len(d),seed=42)
       return x.map(lambda p,y:(tf.image.resize(tf.io.decode_jpeg(tf.io.read_file(p),channels=3),(size,size)),tf.reshape(y,(1,))),num_parallel_calls=tf.data.AUTOTUNE).batch(16).prefetch(tf.data.AUTOTUNE)
      variants=[('cnn_resolution',224,False,False),('cnn_lighting',128,True,False),('cnn_regularized',128,False,True),('cnn_combined',224,True,True)] if task=='06' else [('resnet_lighting',224,True,False),('resnet_finetune',224,False,True),('resnet_combined',224,True,True)]
      for name,size,aug,reg in variants:
       tf.keras.backend.clear_session(); tf.keras.utils.set_random_seed(42); dest=run/name; dest.mkdir(); inp=tf.keras.Input((size,size,3)); x=inp
       if aug: x=L.RandomBrightness(.12,value_range=(0,255),seed=42)(x); x=L.RandomContrast(.15,seed=43)(x)
       if task=='06':
        x=L.Rescaling(1/255)(x)
        for f in [32,64,128]:
         x=L.Conv2D(f,3,padding='same',activation=None if reg else 'relu')(x)
         if reg: x=L.BatchNormalization()(x); x=L.Activation('relu')(x)
         x=L.MaxPooling2D()(x)
        x=L.GlobalAveragePooling2D()(x) if reg else L.Flatten()(x); x=L.Dense(64,activation='relu')(x); x=L.Dropout(.5 if reg else .3)(x)
       else:
        base=tf.keras.applications.ResNet50(weights='imagenet',include_top=False,input_shape=(size,size,3)); base.trainable=False; x=base(tf.keras.applications.resnet50.preprocess_input(x),training=False); x=L.GlobalAveragePooling2D()(x); x=L.Dropout(.3)(x)
       m=tf.keras.Model(inp,L.Dense(1,activation='sigmoid')(x)); train=ds(tr,size,True); val=ds(va,size,False)
       def fit(stage,lr,epochs):
        m.compile(optimizer=tf.keras.optimizers.Adam(lr),loss='binary_crossentropy',metrics=['accuracy']); path=dest/(stage+'.keras'); h=m.fit(train,validation_data=val,epochs=epochs,callbacks=[tf.keras.callbacks.ModelCheckpoint(str(path),monitor='val_loss',save_best_only=True),tf.keras.callbacks.EarlyStopping(monitor='val_loss',patience=5,restore_best_weights=True)],verbose=2); hist=pd.DataFrame(h.history); hist.to_csv(dest/(stage+'_history.csv'),index=False); hist[['loss','val_loss']].plot(); plt.savefig(dest/(stage+'_loss.png')); plt.close(); return path
       path=fit('head',.001 if task=='06' else .0001,30 if task=='06' else 25)
       if task=='07' and reg:
        base.trainable=True
        for layer in base.layers: layer.trainable=layer.name.startswith('conv5_') and not isinstance(layer,L.BatchNormalization)
        path=fit('finetuned',1e-5,12)
       m.save(dest/'best_model.keras'); save_eval(va,m.predict(val,verbose=0).ravel(),dest); (dest/'config.json').write_text(json.dumps(dict(size=size,augmentation=aug,regularized_or_finetuned=reg,seed=42,tensorflow=tf.__version__,checkpoint=str(path))))
     (run/'complete.json').write_text(json.dumps({'status':'complete','split':'validation'})); print(run)
    return main(task, root, out, baseline)
