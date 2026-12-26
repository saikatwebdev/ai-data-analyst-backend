import os

from dotenv import load_dotenv

from fastapi import FastAPI
from app.api.datasets import router as datasets_router
from fastapi.middleware.cors import CORSMiddleware
from app.api.chat import router as chat_router
from app.rag.indexer import index_docuement





load_dotenv()

app = FastAPI(
    title="AI Data Analyst API",
    description="Backend API for the AI Data Analyst and Business INtelligence Agent",
    version="0.1.0",
)

# CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        origin.strip()
        for origin in os.getenv(
            "FRONTEND_ORIGINS",
            "http://localhost:5173,http://127.0.0.1:5173",
        ).split(",")
        if origin.strip()
    ],
    allow_credentials=True,
    allow_headers=["*"],
    allow_methods=["*"],

)

@app.on_event("startup")
async def startup_event():
    index_docuement(
        "data/sales_policy.txt"
    )

app.include_router(datasets_router)
app.include_router(chat_router)




@app.get("/")
def home():
    return {
        "message": "AI Data Analyst API is Running"
    }






