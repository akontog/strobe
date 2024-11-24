
const canvas = document.getElementById("sharedCanvas");
const c_name = document.getElementById("client_name")
const ctx = canvas.getContext("2d");
var soc;

let isDrawing = false;

function getName(event) {
    client_name = c_name.value;
    console.log(client_name);
    // webSocket.send(inputMessage.value)
    // inputMessage.value = ""
    soc = new WebSocket("ws://localhost:1443"); // connect later...
  
    soc.onopen = (sock) => {
        client_info = new Client(client_name, { x: 100, y: 100 })
        init_command = new Command(CommandID.SEND_CLIENT_INFO, client_info)
        soc.send(JSON.stringify(init_command))

        console.log("Connected...");
    };

    soc.onmessage = (message) => {
        const client_dict = JSON.parse(message.data);

        draw_client(client_dict);
    };

    console.log("Connecting to server...");
    // event.preventDefault();

}

document.getElementById('name_button').addEventListener('mouseup', getName);

canvas.addEventListener("mousedown", (e) => {
    isDrawing = true;
    ctx.beginPath();
    ctx.moveTo(e.offsetX, e.offsetY);
    // socket.send(JSON.stringify({ type: "begin", x: e.offsetX, y: e.offsetY }));
});

canvas.addEventListener("mousemove", (e) => {
    if (!isDrawing) return;
    ctx.lineTo(e.offsetX, e.offsetY);
    ctx.stroke();
    // socket.send(JSON.stringify({ type: "draw", x: e.offsetX, y: e.offsetY }));
});

canvas.addEventListener("mouseup", () => {
    isDrawing = false;
    // socket.send(JSON.stringify({ type: "end" }));
});


function draw_client(client_info) {

    for (var nam in client_info) {
        pos = client_info[nam]
        console.log(pos)
        ctx.beginPath();
        ctx.arc(pos.x - 5, pos.y - 5, 10, 0, Math.PI * 2, false);
        ctx.fill();
        let text_width = ctx.measureText(nam).width
        ctx.fillText(nam, pos.x - 5 - text_width/2, pos.y + 25);
    };
};

