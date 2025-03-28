import asyncio
import websockets
import json
import logging
import multiprocessing
import tracking.tracking as tr
from aiohttp import web

# Store connected clients
connected_clients = set()
ips_names = {}
client_dict = {}

# ✅ Handle WebSocket connections
async def handle_client(websocket):
    print("Client connected")
    connected_clients.add(websocket)
    try:
        while True:
            message = await websocket.recv()
            try:
                msg = json.loads(message)
                handle_command(msg, websocket)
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

    for client in connected_clients:
        try:
            await client.send(client_data)
        except websockets.exceptions.ConnectionClosed:
            disconnected_clients.add(client)

    for client in disconnected_clients:
        await handle_closing_client(client)

def handle_command(command, ws):
    id = command.get('id')
    operant = command.get('operant', {})

    client_name = operant.get('name')
    client_pos = operant.get('position')

    if not client_name or client_pos is None:
        return

    match id:
        case 1:  # Init
            client_ip_str = socket_to_str(ws)
            ips_names[client_ip_str] = client_name
            client_dict[client_name] = client_pos
        case 2:  # Move
            client_dict[client_name] = client_pos

def socket_to_str(ws):
    return f"{ws.remote_address[0]}:{ws.remote_address[1]}"

async def wait_clients():
    async with websockets.serve(handle_client, "localhost", 8765):
        logging.info("WebSocket server started on ws://localhost:8765")
        await asyncio.Future()

def start_tracking(queue):
    for data in tr.trackit():
        queue.put(data)

async def process_tracking_data(queue):
    loop = asyncio.get_running_loop()
    while True:
        data = await loop.run_in_executor(None, queue.get, True)
        if not isinstance(data, dict) or 'name' not in data or 'position' not in data:
            continue
        client_dict[data['name']] = data['position']
        await update_clients()

# ✅ Serve all files in "web/" folder
async def start_web_server():
    app = web.Application()

    # Serve static files from "web/"
    app.add_routes([web.static("/", "web", show_index=True)])

    runner = web.AppRunner(app)
    await runner.setup()
    site = web.TCPSite(runner, "localhost", 8080)
    await site.start()
    print(f"HTTP server running at http://localhost:8080")

# ✅ Main function to start everything
async def main():
    queue = multiprocessing.Queue()
    tracking_process = multiprocessing.Process(target=start_tracking, args=(queue,))
    tracking_process.start()

    asyncio.create_task(process_tracking_data(queue))
    asyncio.create_task(start_web_server())  # Start HTTP server
    await wait_clients()

if __name__ == "__main__":
    print("Starting WebSocket + HTTP server")
    multiprocessing.set_start_method("spawn")
    asyncio.run(main())
