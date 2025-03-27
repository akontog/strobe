require('./info.js');

const express = require('express');
//const {spawn} = require('child_process');

// Start Colab server in Python
 //spawn('python', ['colab-server.py']);

// Then start web server (Node.JS)
const webserver = express()
  .use(express.static(__dirname))
  .listen(3000, () => console.log(`Listening on ${3000}`))

