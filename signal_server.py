import asyncio
import websockets
import json

clients = {}

async def handler(websocket):

    role = None
    print("🔌 New connection")

    try:
        async for message in websocket:

            data = json.loads(message)

            if data["type"] == "robot":
                clients["robot"] = websocket
                role = "robot"
                print("🤖 Robot connected")

            elif data["type"] == "operator":
                clients["operator"] = websocket
                role = "operator"
                print("🧑 Operator connected")

            elif data["type"] in ["offer", "answer", "candidate"]:
                target = "robot" if role == "operator" else "operator"
                if target in clients:
                    await clients[target].send(json.dumps(data))

            elif data["type"] == "command":
                if "robot" in clients:
                    await clients["robot"].send(json.dumps(data))

    except:
        print("❌ Disconnected")

    finally:
        if role in clients:
            del clients[role]


async def main():
    print("🚀 WebSocket Server running on ws://localhost:5002")
    async with websockets.serve(handler, "0.0.0.0", 5002):
        await asyncio.Future()

asyncio.run(main())