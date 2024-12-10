import asyncio
import websockets
import json

# Store connected clients
connected_clients = set()

async def handle_client(websocket, path):
    print("Client connected")
    connected_clients.add(websocket)

    try:
        # Send a message to the client
        await websocket.send("Hello, client!")
        print("Message sent to client")

        # Receive a message from the client
        message = await websocket.recv()
        print(f"Message received from client: {message}")

        # Broadcast the message to all connected clients
        await broadcast_message(f"Broadcast: {message}")

        # Send a closing message
        await websocket.send("Goodbye, client!")
    except websockets.exceptions.ConnectionClosed as e:
        print(f"Connection closed: {e}")
    finally:
        connected_clients.remove(websocket)
        print("Closing connection")

async def broadcast_message(message):
    if connected_clients:
        await asyncio.wait([client.send(message) for client in connected_clients])

# Start the server
async def main():
    async with websockets.serve(handle_client, "localhost", 8765):
        print("WebSocket server started on ws://localhost:8765")
        await asyncio.Future()  # Run forever

if __name__ == "__main__":
    asyncio.run(main())
