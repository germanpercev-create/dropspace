from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.responses import HTMLResponse
import json
import os

app = FastAPI()
rooms = {}

# Загружаем наш дизайн сайта
@app.get("/")
async def get_website():
    with open("index.html", "r", encoding="utf-8") as f:
        html_content = f.read()
    return HTMLResponse(html_content)

@app.websocket("/ws/{room_code}")
async def websocket_endpoint(websocket: WebSocket, room_code: str):
    await websocket.accept()
    if room_code not in rooms:
        rooms[room_code] = []
    
    rooms[room_code].append(websocket)
    
    if len(rooms[room_code]) > 1:
        await rooms[room_code][0].send_text(json.dumps({"type": "peer_joined"}))

    try:
        while True:
            data = await websocket.receive_text()
            for client in rooms[room_code]:
                if client != websocket:
                    await client.send_text(data)
    except WebSocketDisconnect:
        if websocket in rooms[room_code]:
            rooms[room_code].remove(websocket)
        if not rooms[room_code]:
            del rooms[room_code]