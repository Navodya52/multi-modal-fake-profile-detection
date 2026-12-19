"""Existing exploratory image Grad-CAM; no weights loaded by this module."""
def gradcam_heatmap(model, image_batch, predicted_class, expected_probability):
    import tensorflow as tf
    if predicted_class not in (0, 1):
        raise ValueError('Binary predicted class required')
    m, x, pred = model, image_batch, predicted_class
    base = next(layer for layer in m.layers
                if isinstance(layer, tf.keras.Model) and 'resnet' in layer.name.lower())
    tail = m.layers[m.layers.index(base) + 1:]
    with tf.GradientTape() as tape:
        a = base(tf.keras.applications.resnet50.preprocess_input(x), training=False)
        tape.watch(a)
        v = a
        for l in tail:
            v = l(v, training=False) if isinstance(l, tf.keras.layers.Dropout) else l(v)
        score = v[0, 0] if pred else 1 - v[0, 0]
    assert abs(float(v[0, 0]) - float(expected_probability)) < 0.001, 'Grad-CAM reconstruction mismatch'
    g = tape.gradient(score, a)
    assert g is not None
    h = tf.nn.relu(tf.reduce_sum(a[0] * tf.reduce_mean(g, axis=(0, 1, 2)), axis=-1))
    h = h / (tf.reduce_max(h) + 1e-08)
    h = tf.image.resize(h[..., None], (224, 224)).numpy().squeeze()
    return h
