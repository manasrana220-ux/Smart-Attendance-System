const { contextBridge, ipcRenderer } = require('electron');

contextBridge.exposeInMainWorld('electronAPI', {
  retry: () => ipcRenderer.send('retry-backend'),
  openLogs: () => ipcRenderer.send('open-logs'),
  exit: () => ipcRenderer.send('exit-app')
});
