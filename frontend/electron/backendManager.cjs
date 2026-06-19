const fs = require('fs');
const path = require('path');
const { spawn, execSync } = require('child_process');
const { app } = require('electron');
const { logBackend, logElectron, writeStartupReport } = require('./logger.cjs');
const { getFreePort } = require('./portUtil.cjs');
const { checkHealth } = require('./healthCheck.cjs');

class BackendManager {
  constructor() {
    this.process = null;
    this.port = 5000;
    this.retries = 0;
    this.maxRetries = 3;
    this.isDev = !app.isPackaged && !__dirname.includes('app.asar');
    this.backendPath = null;
    this.pythonExe = null;
    this.projectRoot = this.isDev 
        ? path.join(__dirname, '../../') 
        : process.resourcesPath;
  }

  getPaths() {
    return {
      app: path.join(this.projectRoot, 'app.py'),
      models: path.join(this.projectRoot, 'models'),
      database: path.join(this.projectRoot, 'database'),
      assets: path.join(this.projectRoot, 'assets'),
      config: path.join(this.projectRoot, 'config'),
      checkDeps: path.join(this.projectRoot, 'check_deps.py')
    };
  }

  async resolvePython() {
    const bundledPython = path.join(this.projectRoot, '.venv', 'Scripts', 'python.exe');
    if (fs.existsSync(bundledPython)) {
        return bundledPython;
    }
    
    // Check system python
    try {
        const out = execSync('python --version', { stdio: 'pipe' });
        if (out.toString().toLowerCase().includes('python')) {
            return 'python';
        }
    } catch(e) {}

    throw new Error('Python executable not found. Bundled Python missing and system Python not available.');
  }

  async validateResources() {
    const paths = this.getPaths();
    
    if (!fs.existsSync(paths.app)) throw new Error(`Missing required file: ${paths.app}`);
    
    // Auto create folders
    const autoCreate = ['logs', 'reports', 'backups', 'captured_attendance', 'Emp_img', 'database', 'assets', 'config', 'models'];
    for (const dir of autoCreate) {
        const fullPath = path.join(this.projectRoot, dir);
        if (!fs.existsSync(fullPath)) {
            fs.mkdirSync(fullPath, { recursive: true });
        }
    }

    // We no longer strictly require a specific model file to exist since mediapipe and dlib handle their own models.
    return true;
  }

  async checkDependencies() {
    const paths = this.getPaths();
    if (!fs.existsSync(paths.checkDeps)) {
        logElectron('WARN', `check_deps.py not found at ${paths.checkDeps}. Skipping dependency check.`);
        return;
    }

    return new Promise((resolve, reject) => {
        const checkProc = spawn(this.pythonExe, [paths.checkDeps], { cwd: this.projectRoot });
        let outData = '';
        
        checkProc.stdout.on('data', d => outData += d);
        checkProc.stderr.on('data', d => outData += d);
        
        checkProc.on('close', (code) => {
            try {
                // Find the JSON part in case there's extra print statements
                const match = outData.match(/\{.*\}/s);
                if (match) {
                    const res = JSON.parse(match[0]);
                    if (res.success) {
                        resolve();
                    } else {
                        reject(new Error(`Missing Python Package(s):\n${res.missing.join('\\n')}`));
                    }
                } else if (code !== 0) {
                    reject(new Error(`Dependency check failed with code ${code}. Output: ${outData}`));
                } else {
                    resolve(); // assume ok if no json but exit 0
                }
            } catch (e) {
                if (code !== 0) {
                    reject(new Error(`Failed to parse dependency check output. Code ${code}. Output: ${outData}`));
                } else {
                    resolve();
                }
            }
        });
    });
  }

  async start(updateStatusCallback) {
    const startTime = Date.now();
    try {
        updateStatusCallback('✓ Resolving Python');
        this.pythonExe = await this.resolvePython();
        this.backendPath = this.getPaths().app;

        updateStatusCallback('✓ Validating Resources');
        await this.validateResources();

        updateStatusCallback('✓ Checking Dependencies');
        await this.checkDependencies();

        updateStatusCallback('✓ Finding Free Port');
        this.port = await getFreePort(5000, 5100);

        updateStatusCallback('✓ Starting FastAPI');
        await this.launchFastAPI();

        updateStatusCallback('✓ Waiting for Backend Health');
        const healthRes = await checkHealth(this.port);
        
        updateStatusCallback('✓ Backend Ready');

        writeStartupReport({
            "Application Version": app.getVersion(),
            "Operating System": process.platform,
            "Python Executable": this.pythonExe,
            "Backend Path": this.backendPath,
            "Selected Port": this.port,
            "Startup Duration (ms)": Date.now() - startTime,
            "Health Check Result": healthRes,
            "Environment": this.isDev ? "Development" : "Production"
        });

        return this.port;

    } catch (error) {
        logElectron('ERROR', `Startup failed: ${error.message}\\n${error.stack}`);
        throw error;
    }
  }

  launchFastAPI() {
    return new Promise((resolve, reject) => {
        logElectron('INFO', `Spawning python: ${this.pythonExe} ${this.backendPath} --port ${this.port}`);
        
        this.process = spawn(this.pythonExe, [this.backendPath, '--port', this.port], {
            cwd: this.projectRoot,
            windowsHide: true,
        });

        this.process.stdout.on('data', (data) => {
            const msg = data.toString().trim();
            if (msg) logBackend('INFO', msg);
        });

        this.process.stderr.on('data', (data) => {
            const msg = data.toString().trim();
            if (msg) logBackend('ERROR', msg);
        });

        this.process.on('error', (err) => {
            logElectron('ERROR', `Failed to start Python process: ${err.message}`);
            reject(err);
        });

        // We assume it spawned successfully if no error within a short time. 
        // Health check will confirm readiness.
        setTimeout(() => resolve(), 1000);

        this.process.on('close', (code) => {
            logElectron('WARN', `Backend process exited with code ${code}`);
            // Logic to handle unexpected exit vs intentional could go here.
        });
    });
  }

  kill() {
    if (this.process) {
        logElectron('INFO', 'Killing Python backend process...');
        try {
            this.process.kill('SIGINT');
        } catch (e) {
            logElectron('ERROR', `Failed to kill process: ${e.message}`);
        }
        this.process = null;
    }
  }
}

module.exports = BackendManager;
