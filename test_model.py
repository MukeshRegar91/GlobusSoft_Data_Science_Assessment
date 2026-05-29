import cv2
import os
import numpy as np

DETECTOR_PATH = "models/face_detection_yunet.onnx"
RECOGNIZER_PATH = "models/face_recognition_sface.onnx"

def resize_image_if_large(img, max_size=800):
    """
    Downscales massive camera images to keep facial features 
    proportional to the neural network's receptive fields.
    """
    h, w = img.shape[:2]
    if max(h, w) > max_size:
        scale = max_size / max(h, w)
        new_w = int(w * scale)
        new_h = int(h * scale)
        img = cv2.resize(img, (new_w, new_h))
    return img

def verify_two_faces(image_path_1: str, image_path_2: str):
    print(f"\n[DEBUG] 🔍 Starting Verification Pipeline...")
    print(f"[DEBUG] Image 1 Path: {image_path_1}")
    print(f"[DEBUG] Image 2 Path: {image_path_2}")
    
    if not os.path.exists(DETECTOR_PATH) or not os.path.exists(RECOGNIZER_PATH):
        return "error", 0.0, {"error": "Model files missing. Run train_model.py first."}

    try:
        # 1. Read images via OpenCV
        img1 = cv2.imread(image_path_1)
        img2 = cv2.imread(image_path_2)

        if img1 is None:
            print(f"[DEBUG] ❌ OpenCV Failed to read Image 1 from: {image_path_1}")
            return "error", 0.0, {"error": f"Could not read Image 1"}
        if img2 is None:
            print(f"[DEBUG] ❌ OpenCV Failed to read Image 2 from: {image_path_2}")
            return "error", 0.0, {"error": f"Could not read Image 2"}

        print(f"[DEBUG] Original Dimensions - Img1: {img1.shape[:2]}, Img2: {img2.shape[:2]}")

        # 2. Normalize image resolution
        img1 = resize_image_if_large(img1)
        img2 = resize_image_if_large(img2)
        print(f"[DEBUG] Normalized Dimensions - Img1: {img1.shape[:2]}, Img2: {img2.shape[:2]}")

        # 3. Initialize OpenCV Face Detector (YuNet) with a 50% confidence threshold
        detector = cv2.FaceDetectorYN.create(DETECTOR_PATH, "", (300, 300), 0.5, 0.3, 5000)
        recognizer = cv2.FaceRecognizerSF.create(RECOGNIZER_PATH, "")

        # 4. Execute Face Detection
        detector.setInputSize((img1.shape[1], img1.shape[0]))
        _, faces1 = detector.detect(img1)
        print(f"[DEBUG] Image 1 Face Detected: {faces1 is not None}")

        detector.setInputSize((img2.shape[1], img2.shape[0]))
        _, faces2 = detector.detect(img2)
        print(f"[DEBUG] Image 2 Face Detected: {faces2 is not None}")

        # Guard Clause: If either image doesn't show a clear face, exit safely
        if faces1 is None or faces2 is None:
            print("[DEBUG] ⚠️ Face isolation failed for one or both images. Aborting inference.")
            return "different person", 0.0, {
                "image_1_boxes": faces1[0][0:4].astype(int).tolist() if faces1 is not None else [],
                "image_2_boxes": faces2[0][0:4].astype(int).tolist() if faces2 is not None else []
            }

        print(f"[DEBUG] ✅ Faces successfully localized. Extracting mathematical embeddings...")

        # 5. Extract structural vector embeddings
        aligned_face1 = recognizer.alignCrop(img1, faces1[0])
        aligned_face2 = recognizer.alignCrop(img2, faces2[0])

        embedding1 = recognizer.feature(aligned_face1)
        embedding2 = recognizer.feature(aligned_face2)

        # 6. Calculate Cosine Metric Alignment
        similarity_score = float(recognizer.match(embedding1, embedding2, cv2.FaceRecognizerSF_FR_COSINE))
        print(f"[DEBUG] Raw Cosine Similarity Metric: {similarity_score}")

        THRESHOLD = 0.36
        verification_result = "same person" if similarity_score >= THRESHOLD else "different person"

        box1 = faces1[0][0:4].astype(int).tolist()
        box2 = faces2[0][0:4].astype(int).tolist()

        return verification_result, round(similarity_score, 4), {"image_1_boxes": [box1], "image_2_boxes": [box2]}

    except Exception as e:
        print(f"[DEBUG] 💥 Catastrophic Exception: {e}")
        return "error", 0.0, {"error_message": str(e)}

# STANDALONE LOCAL TESTING LAYER
if __name__ == "__main__":
    print("\n--- Running Standalone Model Diagnostics ---")
    # Take one of your test images, save it inside D:\webscraping_project named exactly 'my_face.jpg'
    # This block lets you test your model completely independent of your FastAPI web server layout.
    test_file = "my_face.jpg"
    if os.path.exists(test_file):
        result, score, boxes = verify_two_faces(test_file, test_file)
        print(f"\n--- Final Diagnostic Output ---\nResult: {result}\nScore: {score}\nBoxes: {boxes}")
    else:
        print(f"To run diagnostics, drop a face image named '{test_file}' into this folder.")