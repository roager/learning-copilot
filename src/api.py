"""Minimal FastAPI app exposing analyze_training_data as an HTTP tool."""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from src.foundry_agent import ask
from src.tools import analyze_training_data

app = FastAPI(title="LearningCopilot Tools API")


class AnalyzeTrainingRequest(BaseModel):
    course_name: str


class AnalyzeTrainingResponse(BaseModel):
    course: str
    assigned: int
    completed: int
    pending: int
    completion_rate: float
    # None when a course is fully completed and has no pending department.
    highest_pending_department: str | None
    due_date: str
    days_until_due: int


@app.post("/tools/analyze-training", response_model=AnalyzeTrainingResponse)
def analyze_training(request: AnalyzeTrainingRequest) -> dict:
    try:
        return analyze_training_data(request.course_name)
    except ValueError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


class AgentAskRequest(BaseModel):
    message: str


class AgentAskResponse(BaseModel):
    answer: str


# include_in_schema=False keeps this route out of /openapi.json, which is
# consumed by the LearningComplianceTool in Foundry. Exposing it would let
# LearningCopilot call itself recursively.
@app.post("/agent/ask", response_model=AgentAskResponse, include_in_schema=False)
def agent_ask(request: AgentAskRequest) -> dict:
    try:
        return {"answer": ask(request.message)}
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc
