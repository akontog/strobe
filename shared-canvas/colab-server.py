import asyncio
import websockets
import json
from threading import Thread
import logging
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
            handle_command(message,websocket)
           
            await update_clients()

            # Send a closing message
    except websockets.exceptions.ConnectionClosed as e:
        logging.info(f"Connection closed: {e}")
        await handle_closing_client(websocket)

async def handle_closing_client(websocket):
    socket_str = socket_to_str(websocket)
    client_name = ips_names[socket_str]
    del client_dict[client_name]
    del ips_names[socket_str] 
    connected_clients.remove(websocket)
    await update_clients()
#    finally:
#        print("Closing connection")

async def update_clients():
    client_data =  json.dumps(client_dict)
    for client in connected_clients:
        await client.send(client_data)

def handle_command(command, ws):
    command = json.loads(command)
   
    id = command['id']
    operant = command['operant']
    client_name = operant['name']
    client_pos = operant['position']

    match id:
        case 1: # Init
            client_ip_str = socket_to_str(ws)
            ips_names[client_ip_str] = client_name
            client_dict[client_name] = client_pos
 
        case 2: # Move
            client_dict[client_name] = client_pos

def socket_to_str(ws) :
    client_ip_port = ws.remote_address
    client_ip_str = client_ip_port[0] + ":" + str(client_ip_port[1])
    return client_ip_str

# Start the server
async def wait_clients():
    async with websockets.serve(handle_client, "localhost", 8765):
        logging.info("WebSocket server started on ws://localhost:8765")
        await asyncio.Future()  # Run forever

async def wait_track():
    thread = Thread(target=tr.trackit)
    thread.start()
    await asyncio.get_running_loop().run_in_executor(None, thread.join)

async def main():
    await asyncio.gather(*[
 #       wait_clients(),
        wait_track(),
    ])

if __name__ == "__main__":
    print("Starting collaboration server *and* tracker")
    asyncio.run(main())
