
import tensorflow as tf
from tensorflow import keras
from tensorflow.keras.preprocessing import image
from tensorflow.keras.applications.efficientnet import preprocess_input, decode_predictions
import numpy as np
import os
    
# Ensure TensorFlow version compatibility
# print("TensorFlow version:", tf.__version__)

# Define function to make prediction
def predict_image(img):
    print("TensorFlow version:", tf.__version__)
    # Use relative path based on current working directory
    model_path = os.path.join(os.path.dirname(__file__), 'EfficeintNet.h5')
    model = tf.keras.models.load_model(model_path)
    image = img.resize((32, 32))
    processed_img = keras.utils.img_to_array(image)
    processed_img = np.expand_dims(processed_img, axis=0)
    prediction = model.predict(processed_img)
    return 1 - round(prediction[0][0])  # Inverted: 1 for FAKE, 0 for REAL
