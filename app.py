import traceback
import uvicorn

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.backend import run_travel_agent

app = FastAPI(
    title="TripMate AI",
    description="LangGraph Multi-Agent Travel Planner API",
    version="1.0.0"
)

# Request model
class TravelRequest(BaseModel):
    message: str
    thread_id: str | None = None


# Response model
class TravelResponse(BaseModel):
    success: bool
    thread_id: str
    answer: str
    flight_results: str
    hotel_results: str
    itinerary: str
    llm_calls: int


# Main travel endpoit
@app.post("/api/travel", response_model=TravelResponse)  #resonse must match structure of TravelResponse
async def travel_planner(request_data: TravelRequest):
    try:
        user_message = request_data.message.strip()

        if not user_message:
            raise HTTPException(
                status_code=400,
                detail="Message cannot be empty."
            )

        result = run_travel_agent(
            user_input=user_message,
            thread_id=request_data.thread_id
        )

        return {
            "success": True,
            "thread_id": result["thread_id"],
            "answer": result["answer"],
            "flight_results": result["flight_results"],
            "hotel_results": result["hotel_results"],
            "itinerary": result["itinerary"],
            "llm_calls": result["llm_calls"]
        }

    except HTTPException:
        raise

    except Exception as e:
        print("ERROR:", e)
        traceback.print_exc()

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


# Health check
@app.get("/health")
async def health_check():
    return {
        "statu": "ok",
        "message": "TripMate AI API is running"
    }


if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )





