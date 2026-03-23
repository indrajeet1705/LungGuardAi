from fastapi import APIRouter, UploadFile, File, HTTPException
from backend.ml.image_predictor import predict_image

router = APIRouter(prefix="/api/image", tags=["Image Prediction"])

ALLOWED_TYPES = {"image/jpeg", "image/png", "image/jpg", "image/bmp", "image/webp"}
MAX_SIZE_BYTES = 15 * 1024 * 1024  # 15 MB


@router.post("/predict")
async def predict_ct_scan(file: UploadFile = File(...)):
    if file.content_type not in ALLOWED_TYPES:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{file.content_type}'. Allowed: JPEG, PNG, BMP, WEBP.",
        )
    data = await file.read()
    if len(data) > MAX_SIZE_BYTES:
        raise HTTPException(status_code=400, detail="File too large. Max allowed size is 15 MB.")
    try:
        result = predict_image(data)
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")

    return {"status": "success", "data": result}
