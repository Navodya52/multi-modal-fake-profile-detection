"""Extracted historical algorithm; callable only, with optional imports deferred.
See docs/reproducibility/code_provenance.json. No model is run at import.
"""

def run_baseline(split_root, output_root, sanity_gate_path, kind):
    from pathlib import Path
    import pandas as pd, numpy as np, tensorflow as tf, matplotlib.pyplot as plt
    import json, hashlib, datetime
    from sklearn.metrics import classification_report, confusion_matrix, ConfusionMatrixDisplay, roc_auc_score, average_precision_score, f1_score
    if kind not in ('cnn','resnet50'):
        raise ValueError('Choose cnn or resnet50')
    ROOT=Path(split_root)
    OUT=Path(output_root)
    OUT.mkdir(exist_ok=True)

    SEED = 42

    tf.keras.utils.set_random_seed(SEED)

    train = pd.read_csv(ROOT/'train_split.csv')

    val = pd.read_csv(ROOT/'validation_split.csv')

    assert len(train)==1429 and len(val)==306

    for df, name, counts in [(train,'train',{0:757,1:672}),(val,'validation',{0:162,1:144})]:
        assert df.label.value_counts().to_dict()==counts
        assert df.split.eq(name).all() and df.image_path.is_unique
        assert df.class_label.map({'Real':0,'Fake':1}).eq(df.label).all()
        assert df.filepath.map(lambda x: Path(x).is_file()).all(), 'Missing copied image files'

    assert not set(train.group_id)&set(val.group_id)

    assert not set(train.sha256)&set(val.sha256)

    assert not set(train.image_path)&set(val.image_path)

    fingerprint = {f:hashlib.sha256((ROOT/f).read_bytes()).hexdigest() for f in ['train_split.csv','validation_split.csv']}

    print('Verified manifests:', fingerprint)

    print('GPU:',tf.config.list_physical_devices('GPU'))

    def dataset(df, size, batch=32, shuffle=False):
        ds=tf.data.Dataset.from_tensor_slices((df.filepath.astype(str).to_numpy(),df.label.to_numpy(dtype='float32')))
        if shuffle: ds=ds.shuffle(len(df),seed=SEED,reshuffle_each_iteration=True)
        def load(path,y):
            x=tf.io.decode_jpeg(tf.io.read_file(path),channels=3)
            x=tf.image.resize(x,(size,size))
            return x,tf.reshape(y,(1,))
        return ds.map(load,num_parallel_calls=tf.data.AUTOTUNE).batch(batch).prefetch(tf.data.AUTOTUNE)

    def cnn(regularize=False):
        L=tf.keras.layers
        x0=tf.keras.Input((128,128,3)); x=L.Rescaling(1./255)(x0)
        for filters in [32,64,128]:
            x=L.Conv2D(filters,3,padding='same',activation='relu')(x)
            x=L.MaxPooling2D()(x)
        x=L.Flatten()(x); x=L.Dense(64,activation='relu')(x)
        if regularize: x=L.Dropout(.3)(x)
        return tf.keras.Model(x0,L.Dense(1,activation='sigmoid')(x))

    def compile_model(model,lr):
        model.compile(optimizer=tf.keras.optimizers.Adam(lr),loss='binary_crossentropy',metrics=['accuracy',tf.keras.metrics.AUC(name='auc')])

    def evaluate(model, df, ds, folder, name):
        y=df.label.to_numpy(); prob=model.predict(ds,verbose=0).ravel()
        pred=(prob>=.5).astype(int)
        assert len(prob)==len(y) and np.isfinite(prob).all()
        report=classification_report(y,pred,labels=[0,1],target_names=['Real','Fake'],output_dict=True,zero_division=0)
        report.update({'roc_auc':float(roc_auc_score(y,prob)), 'average_precision':float(average_precision_score(y,prob)), 'threshold':.5})
        (folder/f'{name}_metrics.json').write_text(json.dumps(report,indent=2))
        df[['image_path','label','group_id']].assign(fake_probability=prob,prediction=pred).to_csv(folder/f'{name}_predictions.csv',index=False)
        ConfusionMatrixDisplay(confusion_matrix(y,pred,labels=[0,1]),display_labels=['Real','Fake']).plot()
        plt.savefig(folder/f'{name}_confusion_matrix.png',bbox_inches='tight'); plt.show(); plt.close()
        print(json.dumps(report,indent=2)); return report

    def save_history(history,folder,name):
        h=pd.DataFrame(history.history); h.to_csv(folder/f'{name}_history.csv',index_label='epoch_zero_based')
        for metric in ['loss','accuracy']:
            h[[c for c in [metric,'val_'+metric] if c in h]].plot(title=metric)
            plt.xlabel('Epoch (zero-based)'); plt.savefig(folder/f'{name}_{metric}.png',bbox_inches='tight'); plt.show(); plt.close()

    def run_folder(task):
        folder=OUT/task/datetime.datetime.now().strftime('%Y%m%d_%H%M%S_%f'); folder.mkdir(parents=True)
        (folder/'config.json').write_text(json.dumps({'seed':SEED,'manifest_sha256':fingerprint,'tensorflow':tf.__version__,'numpy':np.__version__,'threshold':.5},indent=2)); return folder

    if kind == 'cnn':
        gate=json.loads((Path(sanity_gate_path)).read_text())
        assert gate['passed'] and gate['manifest_sha256']==fingerprint, 'Complete Task 02 on these manifests first'
        folder=run_folder('03_cnn')
        model=cnn(True); compile_model(model,.001); model.summary()
        train_ds=dataset(train,128,32,True); val_ds=dataset(val,128,32)
        callbacks=[tf.keras.callbacks.ModelCheckpoint(str(folder/'best_model.keras'),monitor='val_loss',save_best_only=True),tf.keras.callbacks.EarlyStopping(monitor='val_loss',patience=5,restore_best_weights=True)]
        history=model.fit(train_ds,validation_data=val_ds,epochs=30,callbacks=callbacks,verbose=2)
        save_history(history,folder,'cnn')
        model=tf.keras.models.load_model(folder/'best_model.keras')
        r=evaluate(model,val,val_ds,folder,'validation')
        print('Majority baseline accuracy:',val.label.value_counts(normalize=True).max())
        print('Saved:',folder)
    else:
        folder=run_folder('04_resnet50')
        L=tf.keras.layers
        base=tf.keras.applications.ResNet50(weights='imagenet',include_top=False,input_shape=(224,224,3)); base.trainable=False
        inputs=tf.keras.Input((224,224,3))
        x=tf.keras.applications.resnet50.preprocess_input(inputs)
        x=base(x,training=False); x=L.GlobalAveragePooling2D()(x); x=L.Dropout(.3)(x)
        model=tf.keras.Model(inputs,L.Dense(1,activation='sigmoid')(x))
        compile_model(model,.0001); model.summary()
        train_ds=dataset(train,224,16,True); val_ds=dataset(val,224,16)
        callbacks=[tf.keras.callbacks.ModelCheckpoint(str(folder/'best_model.keras'),monitor='val_loss',save_best_only=True),tf.keras.callbacks.EarlyStopping(monitor='val_loss',patience=5,restore_best_weights=True)]
        history=model.fit(train_ds,validation_data=val_ds,epochs=25,callbacks=callbacks,verbose=2)
        save_history(history,folder,'resnet50')
        model=tf.keras.models.load_model(folder/'best_model.keras')
        r=evaluate(model,val,val_ds,folder,'validation')
        print('Saved:',folder)
    return folder
