# import socket programming library
import socket
import struct

# import thread module
from _thread import *
import threading

print_lock = threading.Lock()


# thread function
def threaded(c, client):
    # Send client id to certain client.
    # TODO: add client to list
    c.sendall(struct.pack('!i', client))
    try: 
      while True:

        # data received from client
        data = c.recv(8)
        if (len(data) == 8):
            x, y = struct.unpack('!ii', data) 
            x = (x + 10) % 100 
            y = (y + 10) % 100
            print(x,y)
            c.sendall(struct.pack('!ii', x,  y))

    # connection closed
    finally:
      c.close()


def Main():
    client_id = 0

    host = ""

    # reserve a port on your computer
    # in our case it is 12345 but it
    # can be anything
    port = 12345
    s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1) 
    s.bind((host, port))
    print("socket binded to port", port)

    # put the socket into listening mode
    s.listen(5)
    print("socket is listening")

    # a forever loop 
    try:
          while True:
            # establish connection with client
            con, addr = s.accept()
            # lock acquired by client
            
            with print_lock:
                print('Connected to :', addr[0], ':', addr[1])
          
            # Start a new thread and return its identifier
            start_new_thread(threaded, (con,  client_id))
 
            # Increase cliend id
            client_id = client_id + 1
    except KeyboardInterrupt: 
        s.close()
    s.close()


if __name__ == '__main__':
    Main()
