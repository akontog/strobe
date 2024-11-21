const canvas = document.getElementById("sharedCanvas");
const ctx = canvas.getContext("2d");
const socket = new WebSocket("ws://localhost:1443");

let isDrawing = false;

canvas.addEventListener("mousedown", (e) => {
    isDrawing = true;
    ctx.beginPath();
    ctx.moveTo(e.offsetX, e.offsetY);
    socket.send(JSON.stringify({ type: "begin", x: e.offsetX, y: e.offsetY }));
});

canvas.addEventListener("mousemove", (e) => {
    if (!isDrawing) return;
    ctx.lineTo(e.offsetX, e.offsetY);
    ctx.stroke();
    socket.send(JSON.stringify({ type: "draw", x: e.offsetX, y: e.offsetY }));
});

canvas.addEventListener("mouseup", () => {
    isDrawing = false;
    socket.send(JSON.stringify({ type: "end" }));
});

socket.onmessage = (message) => {
    const data = JSON.parse(message.data);

    if (data.type === "begin") {
        ctx.beginPath();
        ctx.moveTo(data.x, data.y);
    } else if (data.type === "draw") {
        ctx.lineTo(data.x, data.y);
        ctx.stroke();
    }
};