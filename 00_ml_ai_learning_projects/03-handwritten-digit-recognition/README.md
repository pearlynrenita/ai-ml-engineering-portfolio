# Handwritten digit recognition

[View the executed notebook](notebooks/handwritten_digit_recognition.ipynb)

Original capstone by Chandru S and Pearlyn Renita D · PRCP-1002

Given a single 28 × 28 grayscale image, the network predicts a digit from 0 through 9. It expects a centered, bright digit on a dark background. Full documents and multi-digit strings require separate detection and segmentation.

## Results

The CNN correctly classified **9,865 of 10,000 test images (98.65%)** after three epochs. Among the 135 mistakes, one of the most frequent errors was reading a 5 as a 3 (16 cases). The notebook includes the complete confusion matrix.

![First ten mistakes with actual and predicted labels](errors.png)

## Training design

The revised notebook reserves 6,000 of the original 60,000 training images for validation. The remaining 54,000 images train the model. The 10,000 official test images are scored after training. The earlier notebook monitored test performance during training and used ten epochs. This version uses three epochs for a shorter CPU run. The two results come from different protocols.

Pixels are divided by 255. A convolutional layer learns 32 filters of size 5 × 5, followed by ReLU, 2 × 2 max pooling, flattening, 128 hidden units and a ten-class softmax. Adam optimizes sparse categorical cross-entropy in batches of 200.

## Run in VS Code

From this directory in Anaconda PowerShell, run

```powershell
conda create -n mnist-cnn python=3.12 -y
conda activate mnist-cnn
python -m pip install -r requirements.txt
```

Select the mnist-cnn kernel in the notebook and choose **Run All**. Keras downloads MNIST on first use. No local image directory is required. The last cell demonstrates single-image inference using a test example. For your own digit, pass a 28 × 28 grayscale array with pixel values from 0 to 255 to `predict_digit`.

The recorded run used the CPU build of TensorFlow on Linux. The Windows instructions use the standard TensorFlow package. Results can vary by hardware despite a fixed seed.
