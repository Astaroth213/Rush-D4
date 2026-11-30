const { contextBridge, ipcRenderer } = require('electron');
contextBridge.exposeInMainWorld('d4App', {
  get: (url) => ipcRenderer.invoke('net-get', url),
  data: (lang) => ipcRenderer.invoke('data-get', lang),
  checkUpdate: () => ipcRenderer.invoke('check-update'),
  onUpdated: (cb) => { ipcRenderer.removeAllListeners('atualizado'); ipcRenderer.on('atualizado', (_e, d) => cb(d)); },
  reload: () => ipcRenderer.invoke('reload-page'),
  appVersion: () => ipcRenderer.sendSync('app-version'),
  openReleases: () => ipcRenderer.invoke('open-releases'),
  installUpdate: () => ipcRenderer.invoke('install-update'),
  onInstProg: (cb) => { ipcRenderer.removeAllListeners('inst-prog'); ipcRenderer.on('inst-prog', (_e, d) => cb(d)); }
});
