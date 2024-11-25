require('./info.js');

const express = require('express');
const webserver = express()
  .use(express.static(__dirname))
  .listen(3000, () => console.log(`Listening on ${3000}`))

const { WebSocketServer } = require('ws')
const sockserver = new WebSocketServer({ port: 1443 })

var client_dict = {} // name-data pair. The key is the name ...
var socket_dict = {} // socket-name pairs. The key is the socket.

sockserver.on('connection', ws => {
  //client_info = new Client("name", {x:10,y:10})
  // ws.send(client_info)

  console.log('New client connected!')

  //ws.send('connection established')
  ws.on('close', () => {
    delete socket_dict[ws]
    console.log('Client has disconnected!')
  });

  ws.on('message', message => {
    handle_command(message, ws)
    sockserver.clients.forEach(client => {
      console.log(`distributing positions`)

      str = JSON.stringify(client_dict)
      client.send(str)
    })
  })
  ws.onerror = function () {
    console.log('websocket error')
  }
})

function handle_command(message, ws) {
  
  command = JSON.parse(message)
   console.log(command)
  let id = command.id
  operant = command.operant
  client_name = operant.name
  client_pos = operant.position
  
  socket_dict[ws] = client_name
  
  switch (id) {
    case CommandID.SEND_CLIENT_INFO:
      client_dict[client_name] = client_pos
      break;

    // Το ίδιο!!
    case CommandID.UPDATE_CLIENT_POSITION:
      client_dict[client_name] = client_pos
      break;

  }
  // console.log(client_dict)
}