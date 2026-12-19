"""Original image dataset/CNN/compile helpers; TensorFlow imports are lazy."""
SEED = 42

def dataset(df, size, batch=32, shuffle=False):
    import tensorflow as tf
    ds=tf.data.Dataset.from_tensor_slices((df.filepath.astype(str).to_numpy(),df.label.to_numpy(dtype='float32')))
    if shuffle: ds=ds.shuffle(len(df),seed=SEED,reshuffle_each_iteration=True)
    def load(path,y):
        x=tf.io.decode_jpeg(tf.io.read_file(path),channels=3)
        x=tf.image.resize(x,(size,size))
        return x,tf.reshape(y,(1,))
    return ds.map(load,num_parallel_calls=tf.data.AUTOTUNE).batch(batch).prefetch(tf.data.AUTOTUNE)

def cnn(regularize=False):
    import tensorflow as tf
    L=tf.keras.layers
    x0=tf.keras.Input((128,128,3)); x=L.Rescaling(1./255)(x0)
    for filters in [32,64,128]:
        x=L.Conv2D(filters,3,padding='same',activation='relu')(x)
        x=L.MaxPooling2D()(x)
    x=L.Flatten()(x); x=L.Dense(64,activation='relu')(x)
    if regularize: x=L.Dropout(.3)(x)
    return tf.keras.Model(x0,L.Dense(1,activation='sigmoid')(x))

def compile_model(model,lr):
    import tensorflow as tf
    model.compile(optimizer=tf.keras.optimizers.Adam(lr),loss='binary_crossentropy',metrics=['accuracy',tf.keras.metrics.AUC(name='auc')])

def pixels(path):
    """Finalization input: JPEG, three channels, TensorFlow resize 224x224.

    Do not apply external ResNet normalization a second time: the selected
    graph includes it. Serialized augmentation behavior still needs review.
    """
    import tensorflow as tf
    return tf.image.resize(tf.io.decode_jpeg(tf.io.read_file(path), channels=3), (224, 224))
