require('./info.js');

const express = require('express');
const webserver = express()
  .use(express.static(__dirname))
  .listen(3000, () => console.log(`Listening on ${3000}`))

