const { app, BrowserWindow } = require("electron");
const path = require("path");
const { spawn } = require("child_process");

let pyProc = null;

function startBackend() {
  const backendDir = path.join(__dirname, "..", "..", "backend");
  const python = process.platform === "win32" ? "python" : "python3";

  pyProc = spawn(python, ["-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8008"], {
    cwd: backendDir,
    stdio: "inherit",
  });
}

function createWindow() {
  const win = new BrowserWindow({
    width: 1100,
    height: 750,
    webPreferences: {
      preload: path.join(__dirname, "preload.cjs"),
    },
  });

  // In dev, Vite runs at 5173. In prod you load built files.
  win.loadURL("http://localhost:5173");
}

app.whenReady().then(() => {
  startBackend();
  createWindow();

  app.on("activate", () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on("before-quit", () => {
  if (pyProc) pyProc.kill();
});
