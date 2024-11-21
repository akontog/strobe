
# Import socket module
import socket
import struct
import threading

from tkinter import *

from queue import Queue
import time


 # local host IP '127.0.0.1'
host = '127.0.0.1'
 
    # Define the port on which you want to connect
port = 12345
 
soc = socket.socket(socket.AF_INET,socket.SOCK_STREAM)


pos=(50,50)
 
clients = {}
my_id = -1 # No client id assigned yet

root = Tk()

def key(event):
    print ("pressed", repr(event.char))

def callback(event):
    print("clicked at", event.x, event.y)
    soc.sendall(struct.pack('!ii',event.x, event.y))
#    s.send(message.encode('ascii'))




def receive_thread(queue):
    """Worker thread that performs some I/O or computation."""
    
    # Send initial position
    soc.sendall(struct.pack('!ii',pos[0], pos[1])) 
    while True:
        # Get id
        data = soc.recv(12)
        queue.put(data)

 

def update_gui(queue, canvas):
    """Update the GUI with messages from the queue."""
    try:
        while not queue.empty():
            xy_data = queue.get_nowait()  # Non-blocking get
            x, y, client = struct.unpack('!iii',xy_data)
            canvas.delete("all")
            canvas.create_oval(x,y, x+3, y+3, fill="red")
    except Exception as e:
        print(f"Error: {e}")
    finally:
        root.after(100, lambda: update_gui(queue, canvas))  # Schedule next check

def Main():
   
    # connect to server on local computer
    soc.connect((host, port))

    id_data = soc.recv(1024)

    my_id = struct.unpack('!i', id_data)
    print("MYID: ", my_id[0])

    canvas = Canvas(root, width=100, height=100)
    canvas.bind("<Key>", key)
    canvas.bind("<Button-1>", callback)
    canvas.pack()

# Message queue to communicate between threads
    message_queue = Queue()

    # Start the thread without using lambda or a button
    thread = threading.Thread(target=receive_thread, args=(message_queue,), daemon=True)
    thread.start()

# Schedule GUI updates
    update_gui(message_queue, canvas)

    root.mainloop()
   
    soc.close()
 
if __name__ == '__main__':
    Main()
