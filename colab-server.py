import asyncio
import websockets
import json
import logging

from aiohttp import web

# Store connected clients
connected_clients = set()
ips_names = {}
client_dict = {}

lock = asyncio.Lock()

# ✅ Handle WebSocket connections
async def handle_client(websocket):
    print("Client connected")
    connected_clients.add(websocket)
    try:
        while True:
            message = await websocket.recv()
            try:
                msg = json.loads(message)
                print("Receiving: " + str(msg))
                id = msg.get('id')
                operant = msg.get('operant')    
    
                client_name = operant.get('name')
                client_pos = operant.get('position')
                
                if not client_name or client_pos is None:
                    return

                async with lock:
                    match id:
                        case 1:  # Init
                            client_ip_str = socket_to_str(websocket)
                            ips_names[client_ip_str] = client_name
                            client_dict[client_name] = client_pos
                        case 2:  # Move
                            client_dict[client_name] = client_pos

                await update_clients()
            except json.JSONDecodeError:
                logging.error("Invalid JSON received")
    except websockets.exceptions.ConnectionClosed as e:
        logging.info(f"Connection closed: {e}")
        await handle_closing_client(websocket)
    
async def handle_closing_client(websocket):
    socket_str = socket_to_str(websocket)
    client_name = ips_names.pop(socket_str, None)
    if client_name:
        client_dict.pop(client_name, None)

    connected_clients.discard(websocket)
    await update_clients()

async def update_clients():
    client_data = json.dumps(client_dict)
    disconnected_clients = set()

    # Maybe lock is not needed. There are no other processes/threads in the system.
    async with lock:
        print("Sending " + client_data)
        for client in connected_clients:
            try:
                await client.send(client_data)
            except websockets.exceptions.ConnectionClosed:
                disconnected_clients.add(client)

        for client in disconnected_clients:
            await handle_closing_client(client)

def socket_to_str(ws):
    return f"{ws.remote_address[0]}:{ws.remote_address[1]}"

async def wait_clients():
    async with websockets.serve(handle_client, "localhost", 8765):
        logging.info("WebSocket server started on ws://localhost:8765")
        await asyncio.Future()

# ✅ Serve all files in "web/" folder
async def start_web_server():
    app = web.Application()

    print("Starting WebSocket + HTTP server")
    # Serve static files from "web/"
    app.add_routes([web.static("/", "web", show_index=True)])

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "localhost", 8080)
    await site.start()
    print(f"HTTP server running at http://localhost:8080")

# ✅ Main function to start everything
async def main():
    # asyncio.create_task(start_web_server())
    # await wait_clients() # SOS
    await asyncio.gather(start_web_server(), wait_clients())
    
if __name__ == "__main__":
    asyncio.run(main())
