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
    while True:

        # data received from client
        data = c.recv(1024)
        if not data:
            print('Bye')
            
            # lock released on exit
            print_lock.release()
            break

        # reverse the given string from client
        data = data[::-1]

        # send back reversed string to client
        c.send(data)

    # connection closed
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

    # a forever loop until client wants to exit
    try:
          while True:
            # establish connection with client
            print("-1")
            con, addr = s.accept()
            print("0")
            # lock acquired by client
            
            print_lock.acquire()
            try:
                print('Connected to :', addr[0], ':', addr[1])
            finally:
                print_lock.release()
            print("1")
            # Start a new thread and return its identifier
            start_new_thread(threaded, (con,  client_id))
            print("2")
            # Increase cliend id
            client_id = client_id + 1
            print("3")
    except KeyboardInterrupt: 
        s.close()
    s.close()


if __name__ == '__main__':
    Main()
