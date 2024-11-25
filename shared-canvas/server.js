require('./info.js');

const express = require('express');
const webserver = express()
  .use(express.static(__dirname))
  .listen(3000, () => console.log(`Listening on ${3000}`))

const { WebSocketServer } = require('ws')
const sockserver = new WebSocketServer({ port: 1443 })

var client_dict = {} // name-data pair. The key is the name ...
var ip_dict = {}

sockserver.on('connection', ws => {

  console.log('New client connected!')

  ws.on('close', () => {
    let ip = ws._socket.remoteAddress;
    let name_to_delete = ip_dict[`${ip}`]
    delete ip_dict[`${ip}`]
    delete client_dict[name_to_delete]
    update_clients()
  });

  ws.on('message', message => {
    handle_command(message, ws)
    update_clients()
  })
  ws.onerror = function () {
    console.log('websocket error')
  }
})

function update_clients(){
  sockserver.clients.forEach(client => {
    console.log(`distributing positions`)

    str = JSON.stringify(client_dict)
    client.send(str)
  })
}

function handle_command(message, ws) {

  command = JSON.parse(message)
  console.log(command)
  let id = command.id
  operant = command.operant
  client_name = operant.name
  client_pos = operant.position



  switch (id) {
    case CommandID.SEND_CLIENT_INFO:
      let client_ip = ws._socket.remoteAddress;
      ip_dict[`${client_ip}`] = client_name
      console.log(ip_dict)
      client_dict[client_name] = client_pos
      break;

    // Το ίδιο!!
    case CommandID.UPDATE_CLIENT_POSITION:
      client_dict[client_name] = client_pos
      break;

  }
  // console.log(client_dict)
}