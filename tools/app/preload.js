const { contextBridge, ipcRenderer } = require('electron'); contextBridge.exposeInMainWorld('QUIT', () => ipcRenderer.send('quit'));
