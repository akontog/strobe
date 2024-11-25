
const canvas = document.getElementById("sharedCanvas");
const c_name = document.getElementById("client_name")
const ctx = canvas.getContext("2d");
var soc;

var pos = { x: 200, y: 200 };
var drag = false;
var connected = false;

let isDrawing = false;

function getName(event) {
    client_name = c_name.value;
    console.log(client_name);

    soc = new WebSocket("ws://77.49.164.69:1443"); // connect later...

    soc.onopen = (sock) => {
        client_info = new Client(client_name, { x: pos.x, y: pos.y })
        init_command = new Command(CommandID.SEND_CLIENT_INFO, client_info)
        soc.send(JSON.stringify(init_command))

        console.log("Connected...");
        connected = true;
    };

    soc.onmessage = (message) => {
        const client_dict = JSON.parse(message.data);

        draw_client(client_dict);
    };

    console.log("Connecting to server...");
    // event.preventDefault(); //??

}

document.getElementById('name_button').addEventListener('mouseup', getName);

function inside(x, y) {
    if (x >= pos.x-10 && x <= pos.x + 10 && y >= pos.y -10 && y < pos.y + 10)
        return true;
    return false;
}

canvas.addEventListener("mousedown", (e) => {

    isDrawing = true;
    if (inside(e.offsetX, e.offsetY)) {
        console.log("DRAG")
        drag = true;
    }

    // socket.send(JSON.stringify({ type: "begin", x: e.offsetX, y: e.offsetY }));
});

canvas.addEventListener("mousemove", (e) => {
    if (!isDrawing) return;
    if (drag) {
        pos.x = e.offsetX;
        pos.y = e.offsetY;

        if (connected) {
            client_info = new Client(client_name, { x: pos.x, y: pos.y })
            pos_command = new Command(CommandID.UPDATE_CLIENT_POSITION, client_info)
            soc.send(JSON.stringify(pos_command))
        }
    }
    //send socket...
    // socket.send(JSON.stringify({ type: "draw", x: e.offsetX, y: e.offsetY }));
});

canvas.addEventListener("mouseup", () => {
    isDrawing = false;
    drag = false;
    // socket.send(JSON.stringify({ type: "end" }));
});

function draw_client(client_info) {
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    for (var nam in client_info) {
        let ppos = client_info[nam]
        // console.log(pos)
        ctx.beginPath();
        ctx.arc(ppos.x - 5, ppos.y - 5, 10, 0, Math.PI * 2, false);
        ctx.fill();
        ctx.font = "20px Arial";
        let text_width = ctx.measureText(nam).width
        ctx.fillText(nam, ppos.x - 5 - text_width / 2, ppos.y + 25);
    };
};

