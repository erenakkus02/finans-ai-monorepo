import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "dbip")))
sys.path.append(os.path.abspath(os.path.dirname(__file__)))

import logging
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from dbip.agent.ai_router import FinancialAIAgentRouter
from dbip.data.feature_store import DBIPFeatureStore

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger("DBIP_REST_API")

app = FastAPI(
    title="Digital Banking Intelligence Platform (DBIP) API",
    description="Tüm finansal yapay zeka modellerini ve Otonom AI Ajanını dış dünyaya sunan REST mikroservis.",
    version="1.0.0"
)

class AgentQueryRequest(BaseModel):
    query: str = Field(..., description="Doğal Dilde Yapay Zekaya Sorulacak Soru", example="Nvidia fiyat tahmini nedir?")

class AgentQueryResponse(BaseModel):
    intent: str
    answer: str
    data: dict

try:
    agent_router = FinancialAIAgentRouter()
    feature_store = DBIPFeatureStore()
    logger.info("DBIP REST API Servisleri Aktif.")
except Exception as e:
    logger.error(f"API başlatılırken hata: {e}")

@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "platform": "Digital Banking Intelligence Platform (DBIP)",
        "timescaledb_docker_port": 5433,
        "yfinance_api": "connected"
    }

@app.post("/query-agent", response_model=AgentQueryResponse)
def query_ai_agent(request: AgentQueryRequest):
    try:
        res = agent_router.process_query(request.query)
        return AgentQueryResponse(
            intent=res["intent"],
            answer=res["answer"],
            data=res["data"]
        )
    except Exception as e:
        logger.error(f"Ajan sorgulanırken hata: {e}")
        raise HTTPException(status_code=500, detail=str(e))