const fs = require('fs');
const path = require('path');
const { app } = require('electron');

function getLogDir() {
  const userData = app.getPath('userData');
  const logDir = path.join(userData, 'logs');
  if (!fs.existsSync(logDir)) {
    fs.mkdirSync(logDir, { recursive: true });
  }
  return logDir;
}

function writeLog(filename, severity, moduleName, message) {
  try {
    const logDir = getLogDir();
    const logFile = path.join(logDir, filename);
    const timestamp = new Date().toISOString();
    const formattedMessage = `[${timestamp}] [${severity}] [${moduleName}] ${message}\n`;
    fs.appendFileSync(logFile, formattedMessage);
  } catch (error) {
    console.error('Failed to write log:', error);
  }
}

function logBackend(severity, message) {
  writeLog('backend.log', severity, 'Backend', message);
}

function logElectron(severity, message) {
  writeLog('electron.log', severity, 'Electron', message);
}

function writeStartupReport(reportData) {
  try {
    const logDir = getLogDir();
    const reportFile = path.join(logDir, 'startup_report.txt');
    
    let report = `--- Startup Report ---\n`;
    for (const [key, value] of Object.entries(reportData)) {
        if (Array.isArray(value)) {
            report += `${key}:\n`;
            value.forEach(v => report += `  - ${v}\n`);
        } else {
            report += `${key}: ${value}\n`;
        }
    }
    report += `----------------------\n`;
    
    fs.writeFileSync(reportFile, report);
  } catch (error) {
    console.error('Failed to write startup report:', error);
  }
}

module.exports = {
  getLogDir,
  logBackend,
  logElectron,
  writeStartupReport
};
