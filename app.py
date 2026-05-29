import os
import shutil
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.responses import JSONResponse
from test_model import verify_two_faces  # Import your modular engine

# 1. Initialize the FastAPI Application
app = FastAPI(
    title="GlobusSoft Face Authentication API",
    description="Production-grade FastAPI service utilizing OpenCV DNN (YuNet + SFace) for facial identity verification.",
    version="1.0.0"
)

# Root endpoint for a quick health check
@app.get("/")
def health_check():
    return {"status": "healthy", "message": "Face Authentication API is standing by."}

# 2. Main POST endpoint to accept dual image files
@app.post("/verify")
async def verify_faces(image1: UploadFile = File(...), image2: UploadFile = File(...)):
    """
    Accepts two face images, runs structural detection and embedding extraction,
    and returns verification results with identity metrics and bounding boxes.
    """
    # Create an isolated temporary folder to cache inbound streams
    temp_dir = "temp_uploads"
    os.makedirs(temp_dir, exist_ok=True)
    
    # Define local system storage filepaths
    path1 = os.path.join(temp_dir, image1.filename)
    path2 = os.path.join(temp_dir, image2.filename)
    
    try:
        # Stream the binary payload from memory onto the disk storage layer
        with open(path1, "wb") as buffer:
            shutil.copyfileobj(image1.file, buffer)
            
        with open(path2, "wb") as buffer:
            shutil.copyfileobj(image2.file, buffer)
            
        # 3. Call your modular core inference engine from test_model.py
        verification_result, similarity_score, bounding_boxes = verify_two_faces(path1, path2)
        
        # Handle server error fallback pipeline
        if verification_result == "error":
            raise HTTPException(status_code=500, detail=bounding_boxes.get("error_message", "Unknown internal error"))

        # 4. Construct the precise response payload format required by GlobusSoft
        response_payload = {
            "verification_result": verification_result,
            "similarity_score": similarity_score,
            "bounding_boxes": bounding_boxes
        }
        return JSONResponse(content=response_payload, status_code=200)

    except Exception as e:
        return JSONResponse(content={"error": f"API Request handling error: {str(e)}"}, status_code=500)
        
    finally:
        # 5. Resource Cleanup Layer: Clean temporary images to avoid bloating D drive storage
        for temp_path in [path1, path2]:
            if os.path.exists(temp_path):
                try:
                    os.remove(temp_path)
                except Exception:
                    pass  # Fail silently if handle is still locked temporarily