""" from threading import Lock, Thread
from typing import Literal

from fastapi import FastAPI, HTTPException, UploadFile
from pydantic import BaseModel, Field """

from .pathPlanning.pathGeneration import GridPath
#from .protocol.encoder import ProtocolEncoder
#from .audio.dtmf_generator import DTMFGenerator
from .vision.vision import Vision


""" app = FastAPI()
lock = Lock()

vision = Vision()

state = {"status": "idle", "error": None}


class Course(BaseModel):
    max_x: int
    max_y: int
    start: tuple[int, int]
    destination: tuple[int, int]
    obstacles: list[tuple[int, int]]


class Route(BaseModel):
    waypoints: list[tuple[int, int]]
    # Initial heading in tenths of a radian, counterclockwise from +x.
    direction: int = Field(default=15, ge=0, le=62, strict=True)


@app.post("/vision/analyze")
async def analyze_image(image: UploadFile):
    image_bytes = await image.read()
    vision.find_obsticals(True)

    if not image_bytes:
        raise HTTPException(status_code=400, detail="Image is empty")

    # Replace this fixed example with the vision result when it is available.

    #return {
    #    "status": "test_data",
    #    "filename": image.filename,
    #    "size_bytes": len(image_bytes),
    #    "obstacles": [(1, 2), (2, 3)],
    #    "direction": 15,
    #}

    return {
        "status": "from_image",
        #"filename": image.filename,
        #"size_bytes": len(image_bytes),
        "obstacles": vision.get_obstacles,
        "direction": vision.get_robot_rot,
        "start":     vision.get_robot,
        "end":       vision.get_end,
    }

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
        packets = ProtocolEncoder().encode(route.waypoints, direction=route.direction)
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
        return state.copy() """
 

def main():
    vision = Vision()
    
    vision.find_obsticals(True)
    x, y = vision.get_grid_size()
    start = vision.get_robot()
    end = vision.get_end()
    obs = vision.get_obstacles()
    path = GridPath(x-1,y-1, start, end, obs)
    print(path.getPath())
    #import uvicorn

    #uvicorn.run(app, host="127.0.0.1", port=8000)
