import io
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from backend.schemas import ReportRequest
from backend.utils.report_generator import generate_report

router = APIRouter(prefix="/api/report", tags=["Report Generation"])


@router.post("/generate")
async def generate_medical_report(request: ReportRequest):
    try:
        pdf_bytes = generate_report(
            patient_info=request.patient_info.model_dump(),
            image_result=(request.image_result.model_dump()
                          if request.image_result else None),
            tabular_result=(request.tabular_result.model_dump()
                            if request.tabular_result else None),
            symptoms=request.symptoms or [],
        )
        safe_name = request.patient_info.name.replace(" ", "_")
        return StreamingResponse(
            io.BytesIO(pdf_bytes),
            media_type="application/pdf",
            headers={
                "Content-Disposition":
                    f'attachment; filename="LungGuard_Report_{safe_name}.pdf"'
            },
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Report generation failed: {e}")
