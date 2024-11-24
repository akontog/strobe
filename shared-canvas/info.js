export const  CommandID = {
  SEND_CLIENT_INFO: 1,
  UPDATE_CLIENT_POSITION: 2
};

// Usage
//const selectedCommand = CommandID.SEND_CLIENT_INFO;
//console.log(selectedCommand); // Output: 1



export class Client {
    constructor(name, position) {
      this.name = name;
      this.position = position;
    }
 }

 export class Command {
    constructor(id, operants){
      this.command_id = id;
      this.opperants = operants;
    }
 }