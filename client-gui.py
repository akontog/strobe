
# Import socket module
import socket
import struct

from tkinter import *

 # local host IP '127.0.0.1'
host = '127.0.0.1'
 
    # Define the port on which you want to connect
port = 12345
 
s = socket.socket(socket.AF_INET,socket.SOCK_STREAM)

# message you send to server
message = "shaurya says geeksforgeeks"

 
root = Tk()

def key(event):
    print ("pressed", repr(event.char))

def callback(event):
    print("clicked at", event.x, event.y)
    s.sendall(struct.pack('!ii',event.x, event.y))
    s.send(message.encode('ascii'))

def animation():
     root.after(20, animation)


def Main():
   
    print("1")
    # connect to server on local computer
    s.connect((host, port))
    print("2")
    data = s.recv(1024)
    print("3")
    my_id = struct.unpack('!i', data)
    print("MYID: ", my_id[0])
    print("4")
  #  canvas = Canvas(root, width=100, height=100)
   # canvas.bind("<Key>", key)
   # canvas.bind("<Button-1>", callback)
  #  canvas.pack()

   # root.mainloop()
    while True:
 
        # message sent to server
        s.send(message.encode('ascii'))
 
        # message received from server
        data = s.recv(1024)
 
        # print the received message
        # here it would be a reverse of sent message
        print('Received from the server :',str(data.decode('ascii')))
 
        # ask the client whether he wants to continue
        ans = input('\nDo you want to continue(y/n) :')
        if ans == 'y':
            continue
        else:
            break
    # close the connection
    s.close()
 
if __name__ == '__main__':
    Main()
