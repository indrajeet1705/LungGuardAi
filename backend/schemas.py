from pydantic import BaseModel
from typing import Optional, List, Dict


class PatientInfo(BaseModel):
    name: str
    age: int
    gender: str
    date_of_birth: Optional[str] = None


class ImagePredictionResult(BaseModel):
    predicted_class: str
    is_cancer: bool
    confidence: float
    probabilities: Dict[str, float]
    cancer_probability: float


class BinaryResult(BaseModel):
    prediction: str
    has_cancer: bool
    cancer_probability: float
    no_cancer_probability: float
    confidence: float


class SeverityResult(BaseModel):
    risk_level: str
    confidence: float
    probabilities: Dict[str, float]
    top_risk_factors: Optional[List] = []


class TabularPredictionResult(BaseModel):
    binary: Optional[BinaryResult] = None
    severity: Optional[SeverityResult] = None


class ReportRequest(BaseModel):
    patient_info: PatientInfo
    image_result: Optional[ImagePredictionResult] = None
    tabular_result: Optional[TabularPredictionResult] = None
    symptoms: Optional[List[str]] = []
