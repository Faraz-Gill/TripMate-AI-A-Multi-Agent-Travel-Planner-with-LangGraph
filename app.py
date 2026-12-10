import traceback
import uvicorn
import logfire

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from backend.backend import run_travel_agent

app = FastAPI(
    title="TripMate AI",
    description="LangGraph Multi-Agent Travel Planner API",
    version="1.0.0"
)

# Configure Logfire
logfire.configure(
    service_name="tripmate-ai-backend",
    environment="production"
)

# monitor system level resource
logfire.instrument_system_metrics()

# Instrument FastAPI
logfire.instrument_fastapi(app)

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

        # Track travel agent execution
        with logfire.span(
            "TripMate Travel Agent Execution",
            thread_id = request_data.thread_id):

            result = run_travel_agent(
                user_input=user_message,
                thread_id=request_data.thread_id
            )

        logfire.info(
            "Travel plan generated successfully",
            thread_id=result["thread_id"],
            llm_calls=result["llm_calls"]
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
        logfire.exception(
            "Travel planning failed"
        )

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

@app.get("/logfire-test")
async def logfire_test():

    logfire.info("TripMate AI Logfire test successful")

    return {
        "status": "success",
        "message": "Logfire test event sent"
    }

if __name__ == "__main__":
    uvicorn.run(
        "app:app",
        host="127.0.0.1",
        port=8000,
        reload=True
    )





