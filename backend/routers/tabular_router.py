from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field
from backend.ml.tabular_predictor import predict_binary, predict_severity

router = APIRouter(prefix="/api/tabular", tags=["Tabular Prediction"])


class PatientAttributes(BaseModel):
    # ── Demographics ──────────────────────────────────────────────────────────
    gender: str = Field(..., description="'M' or 'F'")
    age: int    = Field(..., ge=1, le=120)

    # ── Survey-style binary features (1 = No/Low, 2 = Yes/High) ──────────────
    smoking:             int = Field(1, ge=1, le=2)
    yellow_fingers:      int = Field(1, ge=1, le=2)
    anxiety:             int = Field(1, ge=1, le=2)
    peer_pressure:       int = Field(1, ge=1, le=2)
    chronic_disease:     int = Field(1, ge=1, le=2)
    fatigue:             int = Field(1, ge=1, le=2)
    allergy:             int = Field(1, ge=1, le=2)
    wheezing:            int = Field(1, ge=1, le=2)
    alcohol_consuming:   int = Field(1, ge=1, le=2)
    coughing:            int = Field(1, ge=1, le=2)
    shortness_of_breath: int = Field(1, ge=1, le=2)
    swallowing_difficulty:int = Field(1, ge=1, le=2)
    chest_pain:          int = Field(1, ge=1, le=2)

    # ── Severity-scale features (1–8 or 1–9 scale) ───────────────────────────
    air_pollution:          int = Field(1, ge=1, le=8)
    dust_allergy:           int = Field(1, ge=1, le=8)
    occ_hazard:             int = Field(1, ge=1, le=8)
    genetic_risk:           int = Field(1, ge=1, le=7)
    chronic_lung_disease:   int = Field(1, ge=1, le=7)
    balanced_diet:          int = Field(4, ge=1, le=7)
    obesity:                int = Field(1, ge=1, le=7)
    passive_smoker:         int = Field(1, ge=1, le=8)
    coughing_of_blood:      int = Field(1, ge=1, le=9)
    weight_loss:            int = Field(1, ge=1, le=9)
    clubbing_finger_nails:  int = Field(1, ge=1, le=9)
    frequent_cold:          int = Field(1, ge=1, le=7)
    dry_cough:              int = Field(1, ge=1, le=7)
    snoring:                int = Field(1, ge=1, le=7)


@router.post("/predict")
async def predict_risk(data: PatientAttributes):
    try:
        gender_bin = 1 if data.gender.strip().upper() == "M" else 0

        # ── Binary model input (survey column names) ───────────────────────────
        binary_input = {
            "GENDER":               gender_bin,
            "AGE":                  data.age,
            "SMOKING":              data.smoking,
            "YELLOW_FINGERS":       data.yellow_fingers,
            "ANXIETY":              data.anxiety,
            "PEER_PRESSURE":        data.peer_pressure,
            "CHRONIC DISEASE":      data.chronic_disease,
            "FATIGUE":              data.fatigue,
            "ALLERGY":              data.allergy,
            "WHEEZING":             data.wheezing,
            "ALCOHOL CONSUMING":    data.alcohol_consuming,
            "COUGHING":             data.coughing,
            "SHORTNESS OF BREATH":  data.shortness_of_breath,
            "SWALLOWING DIFFICULTY":data.swallowing_difficulty,
            "CHEST PAIN":           data.chest_pain,
        }

        # ── Severity model input (patients dataset column names) ───────────────
        severity_input = {
            "Age":                    data.age,
            "Gender":                 gender_bin,
            "Air Pollution":          data.air_pollution,
            "Alcohol use":            data.alcohol_consuming,
            "Dust Allergy":           data.dust_allergy,
            "OccuHazard":             data.occ_hazard,
            "Genetic Risk":           data.genetic_risk,
            "chronic Lung Disease":   data.chronic_lung_disease,
            "Balanced Diet":          data.balanced_diet,
            "Obesity":                data.obesity,
            "Smoking":                data.smoking,
            "Passive Smoker":         data.passive_smoker,
            "Chest Pain":             data.chest_pain,
            "Coughing of Blood":      data.coughing_of_blood,
            "Fatigue":                data.fatigue,
            "Weight Loss":            data.weight_loss,
            "Shortness of Breath":    data.shortness_of_breath,
            "Wheezing":               data.wheezing,
            "Swallowing Difficulty":  data.swallowing_difficulty,
            "Clubbing of Finger Nails": data.clubbing_finger_nails,
            "Frequent Cold":          data.frequent_cold,
            "Dry Cough":              data.dry_cough,
            "Snoring":                data.snoring,
        }

        binary_res   = predict_binary(binary_input)
        severity_res = predict_severity(severity_input)

        return {
            "status": "success",
            "data": {
                "binary":   binary_res,
                "severity": severity_res,
            },
        }
    except FileNotFoundError as e:
        raise HTTPException(status_code=503, detail=str(e))
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Prediction failed: {e}")
