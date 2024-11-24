
const canvas = document.getElementById("sharedCanvas");
const ctx = canvas.getContext("2d");
const socket = new WebSocket("ws://localhost:1443");

let isDrawing = false;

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

socket.onopen = (sock)=>{
    client_info = new Client("name", {x:100,y:100})
    init_command = new Command(CommandID.SEND_CLIENT_INFO, client_info)
    socket.send(JSON.stringify(init_command))
    
    console.log("Connected...");
};

socket.onmessage = (message) => {
    const client_dict = JSON.parse(message.data);
    
    draw_client(client_dict);
};

function draw_client(client_info){
    
    //client_info.forEach(c => { 
        for (var nam in client_info){
        pos = client_info[nam]
        console.log(pos)
        ctx.beginPath();
        ctx.arc(pos.x-5,pos.y-5, 10, 0, Math.PI * 2, false);
        ctx.fill();
        ctx.fillText(nam, pos.x-5, pos.y+30);
    };
};