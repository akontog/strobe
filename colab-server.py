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
        print(client_data)
        await client.send(client_data)

def handle_command(command, ws):
    command = json.loads(command)
#    print(command)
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

def start_tracking(queue):
    """ Runs `tr.trackit()` and sends tracking data to the queue. """
    for data in tr.trackit():  # Assume `trackit()` is a generator
        queue.put(data)

async def process_tracking_data(queue):
    """ Async function to process data from the tracking process. """
    loop = asyncio.get_running_loop()
    while True:
        data = await loop.run_in_executor(None, queue.get)  # Non-blocking queue read
        # print(f"Received tracking data: {data}")
        # Process tracking data (update clients, etc.)
        # Example: Assume data contains {'name': 'client1', 'position': [x, y]}
        
        client_dict[data['name']] = data['position']
        # Should we register the IP of the local clients???

        await update_clients()

async def main():
    queue = multiprocessing.Queue()  # Shared queue for inter-process communication
    tracking_process = multiprocessing.Process(target=start_tracking, args=(queue,))
    tracking_process.start()

    asyncio.create_task(process_tracking_data(queue))  # Run queue listener asynchronously
    await wait_clients()  # Start WebSocket server

if __name__ == "__main__":
    print("Starting collaboration server *and* tracker")
    multiprocessing.set_start_method("spawn")  # Safer for cross-platform use
    asyncio.run(main())
