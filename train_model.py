import os
import urllib.request

def download_production_models():
    print("Switching architecture to lightweight OpenCV DNN (Python 3.14 Optimized)...")
    
    # Create the folder to store our ONNX neural networks
    os.makedirs("models", exist_ok=True)
    
    # Official OpenCV Zoo URLs for YuNet and SFace models
    models = {
        "models/face_detection_yunet.onnx": "https://github.com/opencv/opencv_zoo/raw/main/models/face_detection_yunet/face_detection_yunet_2023mar.onnx",
        "models/face_recognition_sface.onnx": "https://github.com/opencv/opencv_zoo/raw/main/models/face_recognition_sface/face_recognition_sface_2021dec.onnx"
    }
    
    for local_path, url in models.items():
        if not os.path.exists(local_path):
            print(f"Downloading {local_path} from official OpenCV Zoo...")
            urllib.request.urlretrieve(url, local_path)
            print(f"Successfully cached: {local_path}")
        else:
            print(f"{local_path} already exists locally.")
            
    print("🚀 Done! Production models are fully locked and loaded in 'models/' directory.")

if __name__ == "__main__":
    download_production_models()