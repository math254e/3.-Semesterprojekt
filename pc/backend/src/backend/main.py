from threading import Lock, Thread

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

from .pathPlanning.pathGeneration import GridPath
from .protocol.encoder import ProtocolEncoder
from .audio.dtmf_generator import DTMFGenerator


app = FastAPI()
lock = Lock()

state = {"status": "idle", "error": None}


class Course(BaseModel):
    max_x: int
    max_y: int
    start: tuple[int, int]
    destination: tuple[int, int]
    obstacles: list[tuple[int, int]]


class Route(BaseModel):
    waypoints: list[tuple[int, int]]


@app.post("/plan")
def plan(course: Course):
    planner = GridPath(
        course.max_x,
        course.max_y,
        list(course.start),
        list(course.destination),
        [list(obstacle) for obstacle in course.obstacles],
    )

    if not planner.found:
        raise HTTPException(status_code=400, detail="No route found")

    return {"waypoints": planner.getPath()}


def transmit(packets: list[str]):
    try:
        DTMFGenerator().transmit(packets)
    except Exception as error:
        with lock:
            state.update(status="error", error=str(error))
    else:
        with lock:
            state.update(status="idle", error=None)


@app.post("/start")
def start(route: Route):
    try:
        packets = ProtocolEncoder().encode(route.waypoints, direction=15)
    except ValueError as error:
        raise HTTPException(status_code=400, detail=str(error)) from error

    with lock:
        if state["status"] == "sending":
            raise HTTPException(status_code=409, detail="Already sending")

        state.update(status="sending", error=None)

    Thread(target=transmit, args=(packets,), daemon=True).start()
    return {"accepted": True}


@app.get("/status")
def status():
    with lock:
        return state.copy()


def main():
    import uvicorn

    uvicorn.run(app, host="127.0.0.1", port=8000)
