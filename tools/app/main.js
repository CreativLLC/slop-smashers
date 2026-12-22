// The Windows app: one full-screen window with the game. Made by tools/app/build.sh
const { app, BrowserWindow, Menu, ipcMain } = require('electron'); const path = require('path');
app.commandLine.appendSwitch('autoplay-policy', 'no-user-gesture-required');      // music at once, also with only a controller
if (!app.requestSingleInstanceLock()) app.quit();
app.whenReady().then(() => {
  Menu.setApplicationMenu(null); const windowed = process.argv.includes('--window');
  const w = new BrowserWindow({ width: 960, height: 720, fullscreen: !windowed, backgroundColor: '#05070d', show: false, title: 'Slop Smashers', icon: path.join(__dirname, 'icon.png'), webPreferences: { preload: path.join(__dirname, 'preload.js'), contextIsolation: true, sandbox: true, backgroundThrottling: false } });
  w.once('ready-to-show', () => { w.show(); w.focus(); }); w.webContents.setWindowOpenHandler(() => ({ action: 'deny' })); w.webContents.on('will-navigate', e => e.preventDefault()); w.loadFile(path.join(__dirname, 'game', 'index.html'));
  ipcMain.on('quit', () => app.quit());
});
app.on('window-all-closed', () => app.quit());
