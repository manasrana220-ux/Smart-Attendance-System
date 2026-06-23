const { app, BrowserWindow, ipcMain, shell } = require('electron');
const path = require('path');
const fs = require('fs');
const { autoUpdater } = require('electron-updater');

process.on('uncaughtException', (err) => {
  try {
    fs.appendFileSync('C:\\temp\\smart_attend_crash.txt', `[UNCAUGHT] ${err.stack || err}\n`);
  } catch(e){}
  app.quit();
});
process.on('unhandledRejection', (reason) => {
  try {
    fs.appendFileSync('C:\\temp\\smart_attend_crash.txt', `[UNHANDLED REJECTION] ${reason.stack || reason}\n`);
  } catch(e){}
});

const BackendManager = require('./backendManager.cjs');
const { getLogDir, logElectron } = require('./logger.cjs');

let mainWindow;
let loadingWindow;
let backendManager = new BackendManager();

const isDev = !app.isPackaged && !__dirname.includes('app.asar');
let selectedPort = 5000;

// Resolve app icon path (works both in dev and packaged)
function getIconPath() {
  if (app.isPackaged) {
    return path.join(process.resourcesPath, 'app', 'public', 'favicon.ico');
  }
  return path.join(__dirname, '../public/favicon.ico');
}

function createLoadingWindow() {
  loadingWindow = new BrowserWindow({
    width: 650,
    height: 500,
    frame: false,
    icon: getIconPath(),
    webPreferences: {
      preload: path.join(__dirname, 'preload.cjs'),
      nodeIntegration: false,
      contextIsolation: true
    },
    show: false
  });

  loadingWindow.loadFile(path.join(__dirname, 'loading.html'));
  
  loadingWindow.once('ready-to-show', () => {
    loadingWindow.show();
    startBackendWithRetries();
  });
}

function updateStatus(text) {
  if (loadingWindow && !loadingWindow.isDestroyed()) {
    loadingWindow.webContents.executeJavaScript(`window.updateStatus('${text}')`).catch(() => {});
  }
}

function showError(errorMsg) {
  if (loadingWindow && !loadingWindow.isDestroyed()) {
    const escaped = JSON.stringify(errorMsg);
    loadingWindow.webContents.executeJavaScript(`window.showError(${escaped})`).catch(() => {});
  }
}

async function startBackendWithRetries() {
  let attempt = 1;
  const maxAttempts = backendManager.maxRetries;

  while (attempt <= maxAttempts) {
    try {
      logElectron('INFO', `Starting backend (Attempt ${attempt}/${maxAttempts})`);
      selectedPort = await backendManager.start(updateStatus);
      
      // Success! Load the main window
      createMainWindow();
      return;
    } catch (error) {
      logElectron('ERROR', `Backend startup failed on attempt ${attempt}: ${error.message}`);
      
      if (attempt >= maxAttempts) {
        showError(error.message || String(error));
        return;
      }
      
      backendManager.kill();
      updateStatus(`Retrying... (${attempt}/${maxAttempts})`);
      await new Promise(r => setTimeout(r, 2000));
      attempt++;
    }
  }
}

function createMainWindow() {
  mainWindow = new BrowserWindow({
    width: 1280,
    height: 720,
    icon: getIconPath(),
    webPreferences: {
      nodeIntegration: true,
      contextIsolation: false
    },
    autoHideMenuBar: true,
    title: 'Smart Attend',
  });

  // Update base URL based on selected port
  const loadUrl = isDev 
    ? 'http://localhost:5173' 
    : `file://${path.join(__dirname, '../dist/index.html')}`;

  logElectron('INFO', `Loading frontend: ${loadUrl}`);

  if (isDev) {
    mainWindow.loadURL(loadUrl);
  } else {
    mainWindow.loadFile(path.join(__dirname, '../dist/index.html'));
  }

  // Inject the dynamically selected port into the renderer process so it can make API calls correctly
  mainWindow.webContents.on('dom-ready', () => {
    mainWindow.webContents.executeJavaScript(`window.localStorage.setItem('backendPort', '${selectedPort}');`);
  });

  mainWindow.on('ready-to-show', () => {
    if (loadingWindow && !loadingWindow.isDestroyed()) {
      loadingWindow.close();
      loadingWindow = null;
    }
    mainWindow.show();
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

// IPC Events for Error Screen
ipcMain.on('retry-backend', () => {
  if (loadingWindow) {
    loadingWindow.reload();
    loadingWindow.once('ready-to-show', () => {
      startBackendWithRetries();
    });
  }
});

ipcMain.on('open-logs', () => {
  const logDir = getLogDir();
  shell.openPath(logDir);
});

ipcMain.on('exit-app', () => {
  app.quit();
});

// App Lifecycle
app.whenReady().then(() => {
  createLoadingWindow();

  // Configure Auto Updater
  autoUpdater.logger = {
    info: (msg) => logElectron('INFO', `[AutoUpdater] ${msg}`),
    warn: (msg) => logElectron('WARN', `[AutoUpdater] ${msg}`),
    error: (msg) => logElectron('ERROR', `[AutoUpdater] ${msg}`),
  };
  autoUpdater.checkForUpdatesAndNotify();

  autoUpdater.on('update-downloaded', (info) => {
    logElectron('INFO', 'Update downloaded. Quitting and installing...');
    autoUpdater.quitAndInstall(false, true);
  });

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) {
      if (!mainWindow) createLoadingWindow();
      else createWindow();
    }
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') {
    app.quit();
  }
});

app.on('before-quit', () => {
  logElectron('INFO', 'Application is quitting. Terminating backend...');
  backendManager.kill();
});
