import { LowSync } from 'lowdb';
import { JSONFileSync } from 'lowdb/node'; 
import express from 'express'; 
import shortid from 'shortid';
import path from 'path';
import { fileURLToPath } from 'url';

// ESM specific path management helpers
const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

// Initialize the database with the correct constructor syntax (v7 syntax)
const adapter = new JSONFileSync('api-service-registry.json');
const db = new LowSync(adapter, { apiServices: [] }); 

// Manually read the database file into memory on startup
await db.read(); 

const app = express();
app.use(express.json());

// --- Express Config for UI (if needed, otherwise remove these lines) ---
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));
app.use(express.static(path.join(__dirname, 'public')));
app.use('/css/bootstrap', express.static(path.join(__dirname, 'node_modules/bootstrap/dist/css')));

const PORT = 3000;

// Helper to remove outdated API Services (v7 syntax)
const cleanupRegistry = async () => {
    const twentySecondsAgo = Date.now() - 20000; 
    // Filter the array directly
    db.data.apiServices = db.data.apiServices.filter(a => a.lastHeartbeat >= twentySecondsAgo);
    await db.write(); // Persist changes
};
// Use async IIFE to run cleanup as setInterval doesn't respect async directly well
setInterval(() => { cleanupRegistry(); }, 10000); 

// --- API Endpoints (v7 syntax) ---

// 1. Register a REST API Service
app.post('/register', async (req, res) => {
    const { serviceName, host, port, basePath = '', endpoints = [], version = '1.0.0', description = '' } = req.body;
    if (!serviceName || !host || !port) {
        return res.status(400).send('Missing serviceName, host, or port');
    }
    
    const serviceId = `${serviceName}-${shortid.generate()}`;
    const apiServiceInstance = {
        serviceId, serviceName, host, port, basePath, endpoints, version, description,
        status: 'UP', currentLoad: 0, lastHeartbeat: Date.now(),
        registeredAt: new Date().toISOString()
    };

    db.data.apiServices.push(apiServiceInstance); // Direct data manipulation
    await db.write(); // Persist changes
    console.log(`Registered API Service: ${serviceId}`);
    res.status(201).json({ serviceId, message: 'API Service registered successfully' });
});

// 2. Deregister a REST API Service
app.post('/deregister', async (req, res) => {
    const { serviceId } = req.body;
    db.data.apiServices = db.data.apiServices.filter(a => a.serviceId !== serviceId);
    await db.write();
    console.log(`Deregistered API Service: ${serviceId}`);
    res.status(200).send('API Service deregistered');
});

// 3. Heartbeat endpoint
app.post('/heartbeat', async (req, res) => {
    const { serviceId, currentLoad, status } = req.body;
    const apiService = db.data.apiServices.find(a => a.serviceId === serviceId);

    if (apiService) {
        if (currentLoad !== undefined) apiService.currentLoad = currentLoad;
        if (status !== undefined) apiService.status = status;
        apiService.lastHeartbeat = Date.now();
        await db.write(); // Persist updates
        res.status(200).send('Heartbeat and status updated');
    } else {
        res.status(404).send('API Service not found, please re-register');
    }
});

// 4. DISCOVERY: Find the single, least-loaded active API Service
app.get('/discover/one', (req, res) => {
    cleanupRegistry();
    const { name, endpoint, version } = req.query;

    let apiServices = db.data.apiServices.filter(a => a.status === 'UP' || a.status === 'READY');
    if (name) apiServices = apiServices.filter(a => a.serviceName.toLowerCase().includes(name.toLowerCase()));
    if (endpoint) apiServices = apiServices.filter(a => a.endpoints.some(e => e.path && e.path.includes(endpoint)));
    if (version) apiServices = apiServices.filter(a => a.version === version);

    apiServices.sort((a, b) => a.currentLoad - b.currentLoad); 
    const bestApiService = apiServices[0] || null;

    if (bestApiService) {
        res.status(200).json(bestApiService);
    } else {
        res.status(404).send('No suitable API Services found.');
    }
});

// 5. LIST ALL: List all API Services
app.get('/discover/all', (req, res) => {
     cleanupRegistry();
     res.status(200).json(db.data.apiServices);
});

// 6. Get details for a specific API Service by ID
app.get('/services/:serviceId', (req, res) => {
    const apiService = db.data.apiServices.find(a => a.serviceId === req.params.serviceId);

    if (apiService) {
        if (apiService.lastHeartbeat >= (Date.now() - 20000)) {
             res.status(200).json(apiService);
        } else {
             res.status(404).send('API Service is offline/inactive');
        }
    } else {
        res.status(404).send('API Service instance not found');
    }
});

// 7. Web UI Endpoint (v7 syntax)
app.get('/ui', (req, res) => {
    cleanupRegistry();
    const apiServices = db.data.apiServices;
    res.render('index', { 
        apiServices: apiServices,
        pageTitle: 'REST API Service Registry Dashboard'
    });
});

app.get('/health', (req, res) => {
    res.status(200).json({ 
        status: 'ok',
        uiUrl: 'http://localhost:3000/ui'
    });
});

app.get('/dashboard', (req, res) => {
    res.type('text/html');
    res.send(generateRegistryUIDashboard(db.data.apiServices));
});

function generateRegistryUIDashboard(apiServices) {
    const serviceRows = apiServices.map(service => `
        <tr>
            <td><code>${service.serviceId}</code></td>
            <td><strong>${service.serviceName}</strong></td>
            <td><code>${service.host}:${service.port}${service.basePath || ''}</code></td>
            <td><span class="badge ${service.status === 'UP' ? 'bg-success' : 'bg-warning'}">${service.status}</span></td>
            <td><span class="badge bg-info">${service.version || '1.0.0'}</span></td>
            <td>${service.endpoints ? service.endpoints.length + ' endpoints' : 'N/A'}</td>
        </tr>
    `).join('');

    return `
        <!DOCTYPE html>
        <html lang="en">
        <head>
            <meta charset="UTF-8">
            <meta name="viewport" content="width=device-width, initial-scale=1.0">
            <title>REST API Service Registry Dashboard</title>
            <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/css/bootstrap.min.css" rel="stylesheet">
            <link href="https://cdn.jsdelivr.net/npm/bootstrap-icons@1.10.0/font/bootstrap-icons.css" rel="stylesheet">
            <style>
                body {
                    background-color: #1a1a1a;
                    color: #e0e0e0;
                    font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, 'Helvetica Neue', Arial, sans-serif;
                }
                .navbar {
                    background-color: #2d2d2d !important;
                    border-bottom: 1px solid #404040;
                }
                .card {
                    background-color: #2d2d2d !important;
                    border-color: #404040 !important;
                    color: #e0e0e0 !important;
                }
                .card-header {
                    background-color: #333333 !important;
                    border-bottom-color: #404040 !important;
                }
                .badge-success {
                    background-color: #28a745 !important;
                }
                .table-dark {
                    background-color: #2d2d2d;
                }
                .table-dark thead th {
                    border-bottom-color: #404040;
                    background-color: #333333;
                }
                .table-dark td {
                    border-bottom-color: #404040;
                }
                code {
                    background-color: #333333;
                    color: #76d7c4;
                    padding: 2px 6px;
                    border-radius: 3px;
                }
                .metric-value {
                    font-size: 1.5rem;
                    font-weight: bold;
                    color: #17a2b8;
                }
            </style>
        </head>
        <body>
            <nav class="navbar navbar-dark">
                <div class="container-fluid">
                    <span class="navbar-brand mb-0 h1">
                        <i class="bi bi-cloud-check"></i> REST API Service Registry
                    </span>
                </div>
            </nav>

            <div class="container-fluid p-4">
                <div class="card mb-4">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="bi bi-bar-chart"></i> Registry Status</h5>
                    </div>
                    <div class="card-body">
                        <div class="row">
                            <div class="col-md-4 mb-3">
                                <p class="text-muted mb-1">Total API Services</p>
                                <div class="metric-value">${apiServices.length}</div>
                            </div>
                            <div class="col-md-4 mb-3">
                                <p class="text-muted mb-1">Status</p>
                                <span class="badge bg-success">Active</span>
                            </div>
                        </div>
                    </div>
                </div>

                <div class="card">
                    <div class="card-header">
                        <h5 class="mb-0"><i class="bi bi-list"></i> Registered API Services</h5>
                    </div>
                    <div class="card-body p-0">
                        <div style="overflow-x: auto;">
                            <table class="table table-dark table-striped table-hover mb-0">
                                <thead>
                                    <tr>
                                        <th>Service ID</th>
                                        <th>Service Name</th>
                                        <th>Base URL</th>
                                        <th>Status</th>
                                        <th>Version</th>
                                        <th>Endpoints</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    ${apiServices.length > 0 ? serviceRows : '<tr><td colspan="6" class="text-center text-muted py-4">No API Services registered</td></tr>'}
                                </tbody>
                            </table>
                        </div>
                    </div>
                </div>
            </div>

            <script src="https://cdn.jsdelivr.net/npm/bootstrap@5.3.0/dist/js/bootstrap.bundle.min.js"></script>
        </body>
        </html>
    `;
}

let registryServerInstance; 

function gracefulShutdown(signal) {
    console.log(`\n${signal} signal received for API Service Registry Server. Shutting down gracefully.`);
    
    // Attempt to close the Express server first
    registryServerInstance.close(() => {
        console.log('API Service Registry Server closed existing connections.');
        
        // Ensure data is written
        db.write(); 
        
        console.log('Process terminated successfully.');
        process.exit(0); // Explicitly exit
    });

    // Add a timeout fallback in case the server close or db.write hangs
    setTimeout(() => {
        console.error('Graceful shutdown timeout exceeded. Forcing exit.');
        process.exit(1); // Exit with failure code
    }, 5000); // 5 second timeout

}

// Listen for termination signals
process.on('SIGINT', () => gracefulShutdown('SIGINT'));
process.on('SIGTERM', () => gracefulShutdown('SIGTERM'));


registryServerInstance = app.listen(PORT, () => {
    console.log(`REST API Service Registry Server running on http://localhost:${PORT}`);
    console.log(`View UI Dashboard at http://localhost:${PORT}/ui`);
    console.log(`View Dashboard at http://localhost:${PORT}/dashboard`);
});


