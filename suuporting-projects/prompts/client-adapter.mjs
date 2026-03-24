import express from 'express';
import axios from 'axios';
import net from 'net'; 
import os from 'os'; // Use built-in OS module

// Function to check if a port is available using built-in Node.js 'net' module
function isPortAvailable(port) {
    return new Promise((resolve, reject) => {
        const tester = net.createServer()
            .once('error', (err) => {
                if (err.code === 'EADDRINUSE') {
                    resolve(false); // Port is in use
                } else {
                    reject(err); // Some other error occurred
                }
            })
            .once('listening', () => {
                tester.once('close', () => resolve(true)).close(); // Port is free
            })
            .listen(port);
    });
}

/**
 * Function to get the local network IP address using built-in 'os' module
 */
function getLocalIpAddress() {
    const interfaces = os.networkInterfaces();
    for (const name of Object.keys(interfaces)) {
        for (const iface of interfaces[name]) {
            // Skip over internal (i.e. 127.0.0.1) and non-IPv4 addresses
            if (iface.family === 'IPv4' && !iface.internal) {
                return iface.address;
            }
        }
    }
    // Fallback if no external IP is found
    return '127.0.0.1'; 
}


/**
 * AIAgentClient acts as a combined adapter and AI agent host.
 * It manages registration with the registry server and hosts the agent's API.
 */
class AIAgentClient {
    constructor(config) {
        this.agentType = config.agentType.toUpperCase();
        // Use a base port suggestion, default to 4000
        this.basePort = config.servicePort || 4000; 
        this.registryUrl = config.registryUrl;
        this.capabilities = config.capabilities || [];
        // Use our new function instead of the vulnerable 'ip.address()'
        this.host = getLocalIpAddress(); 
        
        this.servicePort = null; // This will hold the actual assigned port

        this.agentId = null;
        this.heartbeatInterval = null;
        this.currentLoad = 0; 

        this.app = express(); 
        this.server = null;
        
        this.setupBaseEndpoints();
        this.setupTerminationHandlers();
    }

    /**
     * Set up the essential health endpoint required by the registry system.
     */
    setupBaseEndpoints() {
        this.app.get('/health', (req, res) => {
            res.status(200).json({ 
                status: 'READY', 
                agentId: this.agentId,
                agentType: this.agentType,
                load: this.currentLoad
            });
        });
    }

    /**
     * Finds the next available port starting from the base port.
     */
    async findAvailablePort() {
        let currentPort = this.basePort;
        const MAX_PORT_SEARCH = 100; // Stop searching after 100 tries to prevent infinite loops

        for (let i = 0; i < MAX_PORT_SEARCH; i++) {
            if (await isPortAvailable(currentPort)) {
                return currentPort;
            }
            console.log(`Port ${currentPort} in use, trying next...`);
            currentPort++;
        }
        throw new Error(`Could not find an available port starting from ${this.basePort} within ${MAX_PORT_SEARCH} attempts.`);
    }


    /**
     * Start the Express server and register with the AI Agent registry.
     * This method now dynamically finds an available port using built-in modules.
     */
    async startAgentService() {
        try {
            this.servicePort = await this.findAvailablePort();

            this.server = this.app.listen(this.servicePort, async () => {
                console.log(`${this.agentType} Agent running on dynamically assigned port ${this.servicePort}`);
                await this.register();
            });

            this.server.on('error', (err) => {
                console.error(`Fatal error starting server on port ${this.servicePort}:`, err.message);
                process.exit(1);
            });

        } catch (error) {
            console.error(error.message);
            process.exit(1);
        }
    }

    /**
     * Register the agent instance with the registry server, including capabilities.
     */
    async register() {
        console.log(`Registering ${this.agentType} at ${this.host}:${this.servicePort}...`);
        try {
            const response = await axios.post(`${this.registryUrl}/register`, {
                agentType: this.agentType,
                host: this.host,
                port: this.servicePort, // Use the dynamically assigned port
                capabilities: this.capabilities
            });
            this.agentId = response.data.agentId;
            console.log(`Registered with Agent ID: ${this.agentId}`);
            this.startHeartbeats();
        } catch (error) {
            console.error('Agent registration failed:', error.message);
        }
    }

    /**
     * Start the periodic heartbeat process to maintain registration status and load info.
     */
    startHeartbeats() {
        // Send heartbeat every 10 seconds, including current load
        this.heartbeatInterval = setInterval(async () => {
            try {
                await axios.post(`${this.registryUrl}/heartbeat`, {
                    agentId: this.agentId,
                    currentLoad: this.currentLoad,
                    status: this.currentLoad > 0 ? 'BUSY' : 'READY' // Simple status logic
                });
                //console.log(`Heartbeat sent for ${this.agentId}. Load: ${this.currentLoad}`);
            } catch (error) {
                console.error(`Heartbeat failed: ${error.message}.`);
            }
        }, 10000); 
    }

    /**
     * Deregister the agent instance and shut down the server gracefully.
     */
    async deregister() {
        if (!this.agentId) return;
        console.log(`Deregistering ${this.agentId}...`);
        clearInterval(this.heartbeatInterval);
        try {
            await axios.post(`${this.registryUrl}/deregister`, {
                agentId: this.agentId
            });
            console.log('Deregistration complete. Shutting down server.');
            this.server.close(); 
        } catch (error) {
            console.error('Deregistration failed:', error.message);
        }
    }

    /**
     * Handle graceful termination signals (e.g., Ctrl+C).
     */
    setupTerminationHandlers() {
        process.on('SIGINT', async () => {
            await this.deregister();
            process.exit();
        });
    }

    /**
     * Interface for the agent to discover other agents by type or capability.
     */
    async discoverAgents(criteria = {}) {
        try {
            const params = new URLSearchParams(criteria).toString();
            // Assuming server uses /discover/all or /discover endpoints
            const response = await axios.get(`${this.registryUrl}/discover/all?${params}`);
            return response.data;
        } catch (error) {
            console.error(`Discovery failed for criteria ${JSON.stringify(criteria)}:`, error.message);
            return [];
        }
    }

    /**
     * Method to manually update the agent's current load
     */
    updateLoad(load) {
        this.currentLoad = load;
    }

    /**
     * Provide access to the internal Express application instance so users can 
     * define their own agent-specific endpoints (e.g., /process-text).
     */
    get expressApp() {
        return this.app;
    }
}

// Export the class using ES Modules syntax
export default AIAgentClient;
