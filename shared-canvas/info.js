const CommandID = {
  SEND_CLIENT_INFO: 1,
  UPDATE_CLIENT_POSITION: 2
};

class Client {
  constructor(name, position) {
    this.name = name;
    this.position = position;
  }
}

class Command {
  constructor(id, operant) {
    this.id = id;
    this.operant = operant;
  }
}

if (typeof window !== 'undefined') {
  window.CommandID = CommandID;
  window.Client = Client;
  window.Command = Command;
} else if (typeof global !== 'undefined') {
  global.CommandID = CommandID;
  global.Client = Client;
  global.Command = Command;
}
