import asyncio
import websockets
import json
import logging
import multiprocessing
import tracking.tracking as tr

# Store connected clients
connected_clients = set()
ips_names = {}
client_dict = {}

async def handle_client(websocket):
    print("Client connected")
    connected_clients.add(websocket)
    try:
        while True:
            message = await websocket.recv()
            msg = json.loads(message)
            handle_command(message, websocket)
            await update_clients()
    except websockets.exceptions.ConnectionClosed as e:
        logging.info(f"Connection closed: {e}")
        await handle_closing_client(websocket)

async def handle_closing_client(websocket):
    socket_str = socket_to_str(websocket)
    client_name = ips_names.get(socket_str, None)
    if client_name:
        client_dict.pop(client_name, None)
        ips_names.pop(socket_str, None)
    connected_clients.discard(websocket)
    await update_clients()

async def update_clients():
    client_data = json.dumps(client_dict)
    for client in connected_clients:
        await client.send(client_data)

def handle_command(command, ws):
    command = json.loads(command)
    id = command['id']
    operant = command['operant']
    client_name = operant['name']
    client_pos = operant['position']

    match id:
        case 1:  # Init
            client_ip_str = socket_to_str(ws)
            ips_names[client_ip_str] = client_name
            client_dict[client_name] = client_pos
        case 2:  # Move
            client_dict[client_name] = client_pos

def socket_to_str(ws):
    client_ip_port = ws.remote_address
    return f"{client_ip_port[0]}:{client_ip_port[1]}"

async def wait_clients():
    async with websockets.serve(handle_client, "localhost", 8765):
        logging.info("WebSocket server started on ws://localhost:8765")
        await asyncio.Future()  # Run forever

def start_tracking():
    """ Runs `tr.trackit()` in a separate process. """
    tr.trackit()  # This function runs independently in a new process.

async def main():
    # Start `trackit()` in a separate process
    tracking_process = multiprocessing.Process(target=start_tracking)
    tracking_process.start()

    # Run WebSocket server asynchronously
    await wait_clients()

if __name__ == "__main__":
    print("Starting collaboration server *and* tracker")
    multiprocessing.set_start_method("spawn")  # Safer for cross-platform use
    asyncio.run(main())
