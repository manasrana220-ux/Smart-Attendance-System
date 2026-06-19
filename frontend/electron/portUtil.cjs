const net = require('net');

function checkPortFree(port) {
  return new Promise((resolve) => {
    const server = net.createServer();
    
    server.once('error', (err) => {
      if (err.code === 'EADDRINUSE') {
        resolve(false);
      } else {
        // Some other error, assume not free or unbindable
        resolve(false);
      }
    });

    server.once('listening', () => {
      server.close();
      resolve(true);
    });

    server.listen(port, '127.0.0.1');
  });
}

async function getFreePort(startPort = 5000, maxPort = 5100) {
  for (let port = startPort; port <= maxPort; port++) {
    const isFree = await checkPortFree(port);
    if (isFree) {
      return port;
    }
  }
  throw new Error(`No free ports found between ${startPort} and ${maxPort}`);
}

module.exports = {
  checkPortFree,
  getFreePort
};
