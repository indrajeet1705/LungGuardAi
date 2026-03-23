from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from backend.routers import image_router, tabular_router, report_router

app = FastAPI(
    title="LungGuard AI API",
    description="Lung Cancer Detection and Risk Assessment — Image & Tabular Models",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(image_router.router)
app.include_router(tabular_router.router)
app.include_router(report_router.router)


@app.get("/", tags=["Health"])
def root():
    return {"message": "LungGuard AI API is running", "docs": "/docs"}


@app.get("/health", tags=["Health"])
def health():
    return {"status": "healthy"}
