const http = require('http');
const { logElectron } = require('./logger.cjs');

function checkHealth(port, timeoutMs = 30000, intervalMs = 1000) {
  return new Promise((resolve, reject) => {
    const startTime = Date.now();
    let lastError = null;

    const interval = setInterval(() => {
      const elapsedTime = Date.now() - startTime;
      
      if (elapsedTime > timeoutMs) {
        clearInterval(interval);
        reject(new Error(`Health check timed out after ${timeoutMs}ms. Last error: ${lastError || 'Unknown'}`));
        return;
      }

      const req = http.get(`http://127.0.0.1:${port}/api/health`, (res) => {
        if (res.statusCode === 200) {
          let data = '';
          res.on('data', chunk => { data += chunk; });
          res.on('end', () => {
            try {
              const parsed = JSON.parse(data);
              if (parsed.status === 'ok') {
                clearInterval(interval);
                resolve(parsed);
              } else {
                lastError = `Status not ok: ${JSON.stringify(parsed)}`;
                logElectron('WARN', `Health check parsed but status not ok: ${lastError}`);
              }
            } catch (e) {
              lastError = `Invalid JSON response: ${e.message}`;
              logElectron('WARN', `Health check failed to parse response: ${e.message}`);
            }
          });
        } else {
          lastError = `HTTP Status: ${res.statusCode}`;
          logElectron('INFO', `Health check still waiting... HTTP ${res.statusCode}`);
        }
      }).on('error', (err) => {
        lastError = err.message;
        logElectron('INFO', `Health check still waiting... connection refused`);
      });
      
      req.end();
    }, intervalMs);
  });
}

module.exports = {
  checkHealth
};
