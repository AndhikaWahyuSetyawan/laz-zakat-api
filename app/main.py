from fastapi import FastAPI, Request, status
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from app.config import settings
from app.database import Base, engine
from app.routers import donatur, laporan, penerimaan
from fastapi.encoders import jsonable_encoder

Base.metadata.create_all(bind=engine)

app = FastAPI(
    title=settings.app_name,
    version="1.0.0",
    description="RESTful API tata kelola penerimaan Zakat dan Infak untuk Lembaga Amil Zakat (LAZ).",
)



@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    safe_errors = []
    for err in exc.errors():
        cleaned = dict(err)
        if "ctx" in cleaned and isinstance(cleaned["ctx"], dict):
            cleaned["ctx"] = {
                k: (str(v) if isinstance(v, Exception) else v)
                for k, v in cleaned["ctx"].items()
            }
        safe_errors.append(cleaned)

    return JSONResponse(
        status_code=status.HTTP_422_UNPROCESSABLE_ENTITY,
        content=jsonable_encoder(
            {
                "error": "VALIDATION_ERROR",
                "message": "Data yang dikirim tidak memenuhi aturan validasi",
                "details": safe_errors,
            }
        ),
    )



@app.exception_handler(Exception)
async def unhandled_exception_handler(request: Request, exc: Exception):
    return JSONResponse(
        status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
        content={
            "error": "INTERNAL_SERVER_ERROR",
            "message": "Terjadi kesalahan internal pada server",
        },
    )


@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok", "service": settings.app_name}


app.include_router(donatur.router)
app.include_router(penerimaan.router)
app.include_router(laporan.router)
