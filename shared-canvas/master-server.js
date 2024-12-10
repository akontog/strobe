require('./info.js');


const express = require('express');
const {spawn} = require('child_process');

spawn('python', ['colab-server.py']);

const webserver = express()
  .use(express.static(__dirname))
  .listen(3000, () => console.log(`Listening on ${3000}`))

