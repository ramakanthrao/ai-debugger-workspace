import express from 'express';
import axios from 'axios';
import net from 'net';
import os from 'os';

/**
 * Check if a port is available using built-in Node.js 'net' module
 * @param {number} port - Port number to check
 * @returns {Promise<boolean>} True if port is available
 */
function isPortAvailable(port) {
  return new Promise((resolve, reject) => {
    const tester = net.createServer()
      .once('error', (err) => {
        if (err.code === 'EADDRINUSE') {
          resolve(false);
        } else {
          reject(err);
        }
      })
      .once('listening', () => {
        tester.once('close', () => resolve(true)).close();
      })
      .listen(port);
  });
}

/**
 * Get the local network IP address using built-in 'os' module
 * @returns {string} Local IP address
 */
function getLocalIpAddress() {
  const interfaces = os.networkInterfaces();
  for (const name of Object.keys(interfaces)) {
    for (const iface of interfaces[name]) {
      if (iface.family === 'IPv4' && !iface.internal) {
        return iface.address;
      }
    }
  }
  return '127.0.0.1';
}

/**
 * RestApiClientAdapter - A generic REST API service adapter with service discovery.
 * Manages registration with a registry server and hosts the service's API endpoints.
 */
class RestApiClientAdapter {
  /**
   * Create a new REST API Client Adapter
   * @param {Object} config - Configuration options
   * @param {string} config.serviceName - Name of the service (e.g., 'entity-verification-api')
   * @param {string} config.serviceType - Type of service (e.g., 'API_SERVER', 'MCP_SERVER')
   * @param {number} [config.servicePort=3000] - Base port to start searching from
   * @param {string} [config.registryUrl] - URL of the registry server (optional)
   * @param {Array<string>} [config.capabilities=[]] - List of service capabilities
   * @param {string} [config.version='1.0.0'] - Service version
   * @param {Object} [config.metadata={}] - Additional service metadata
   */
  constructor(config) {
    this.serviceName = config.serviceName;
    this.serviceType = config.serviceType?.toUpperCase() || 'API_SERVER';
    this.basePort = config.servicePort || 3000;
    this.registryUrl = config.registryUrl || null;
    this.capabilities = config.capabilities || [];
    this.version = config.version || '1.0.0';
    this.metadata = config.metadata || {};
    this.host = getLocalIpAddress();

    this.servicePort = null;
    this.serviceId = null;
    this.heartbeatInterval = null;
    this.startTime = null;
    this.requestCount = 0;
    this.errorCount = 0;

    this.app = express();
    this.server = null;

    // API documentation storage
    this.apiEndpoints = [];

    this.setupMiddleware();
    this.setupBaseEndpoints();
    this.setupTerminationHandlers();
  }

  /**
   * Setup Express middleware
   */
  setupMiddleware() {
    this.app.use(express.json({ limit: '10mb' }));
    this.app.use(express.urlencoded({ extended: true }));

    // Request counter middleware
    this.app.use((req, res, next) => {
      this.requestCount++;
      res.on('finish', () => {
        if (res.statusCode >= 400) {
          this.errorCount++;
        }
      });
      next();
    });
  }

  /**
   * Setup base endpoints (health, info, api-docs)
   */
  setupBaseEndpoints() {
    // Health check endpoint
    this.app.get('/health', (req, res) => {
      const uptime = this.startTime ? Date.now() - this.startTime : 0;
      res.status(200).json({
        status: 'UP',
        serviceId: this.serviceId,
        serviceName: this.serviceName,
        serviceType: this.serviceType,
        version: this.version,
        uptime: uptime,
        timestamp: new Date().toISOString()
      });
    });

    // Detailed health check with metrics
    this.app.get('/health/detailed', (req, res) => {
      const uptime = this.startTime ? Date.now() - this.startTime : 0;
      const memoryUsage = process.memoryUsage();

      res.status(200).json({
        status: 'UP',
        serviceId: this.serviceId,
        serviceName: this.serviceName,
        serviceType: this.serviceType,
        version: this.version,
        host: this.host,
        port: this.servicePort,
        uptime: uptime,
        uptimeFormatted: this.formatUptime(uptime),
        metrics: {
          requestCount: this.requestCount,
          errorCount: this.errorCount,
          errorRate: this.requestCount > 0 
            ? ((this.errorCount / this.requestCount) * 100).toFixed(2) + '%' 
            : '0%'
        },
        memory: {
          heapUsed: Math.round(memoryUsage.heapUsed / 1024 / 1024) + 'MB',
          heapTotal: Math.round(memoryUsage.heapTotal / 1024 / 1024) + 'MB',
          rss: Math.round(memoryUsage.rss / 1024 / 1024) + 'MB'
        },
        capabilities: this.capabilities,
        timestamp: new Date().toISOString()
      });
    });

    // Service info endpoint
    this.app.get('/info', (req, res) => {
      res.status(200).json({
        serviceName: this.serviceName,
        serviceType: this.serviceType,
        version: this.version,
        description: this.metadata.description || '',
        host: this.host,
        port: this.servicePort,
        capabilities: this.capabilities,
        metadata: this.metadata,
        endpoints: this.apiEndpoints.length,
        registryConnected: !!this.serviceId
      });
    });

    // API documentation endpoint
    this.app.get('/api-docs', (req, res) => {
      res.status(200).json({
        serviceName: this.serviceName,
        version: this.version,
        baseUrl: `http://${this.host}:${this.servicePort}`,
        endpoints: this.apiEndpoints
      });
    });

    // OpenAPI/Swagger compatible spec
    this.app.get('/api-docs/openapi', (req, res) => {
      res.status(200).json(this.generateOpenApiSpec());
    });

    // Register base endpoints in documentation
    this.registerEndpoint('GET', '/health', 'Health check endpoint', false);
    this.registerEndpoint('GET', '/health/detailed', 'Detailed health with metrics', false);
    this.registerEndpoint('GET', '/info', 'Service information', false);
    this.registerEndpoint('GET', '/api-docs', 'API documentation', false);
    this.registerEndpoint('GET', '/api-docs/openapi', 'OpenAPI specification', false);
  }

  /**
   * Format uptime in human-readable format
   * @param {number} ms - Uptime in milliseconds
   * @returns {string} Formatted uptime
   */
  formatUptime(ms) {
    const seconds = Math.floor(ms / 1000);
    const minutes = Math.floor(seconds / 60);
    const hours = Math.floor(minutes / 60);
    const days = Math.floor(hours / 24);

    if (days > 0) return `${days}d ${hours % 24}h ${minutes % 60}m`;
    if (hours > 0) return `${hours}h ${minutes % 60}m ${seconds % 60}s`;
    if (minutes > 0) return `${minutes}m ${seconds % 60}s`;
    return `${seconds}s`;
  }

  /**
   * Register an API endpoint for documentation
   * @param {string} method - HTTP method
   * @param {string} path - Endpoint path
   * @param {string} description - Endpoint description
   * @param {boolean} [requiresAuth=true] - Whether auth is required
   * @param {Object} [schema=null] - Request/response schema
   */
  registerEndpoint(method, path, description, requiresAuth = true, schema = null) {
    this.apiEndpoints.push({
      method: method.toUpperCase(),
      path,
      description,
      requiresAuth,
      schema
    });
  }

  /**
   * Generate OpenAPI 3.0 specification
   * @returns {Object} OpenAPI spec
   */
  generateOpenApiSpec() {
    const paths = {};

    this.apiEndpoints.forEach(endpoint => {
      const pathKey = endpoint.path.replace(/:(\w+)/g, '{$1}');
      if (!paths[pathKey]) {
        paths[pathKey] = {};
      }

      paths[pathKey][endpoint.method.toLowerCase()] = {
        summary: endpoint.description,
        security: endpoint.requiresAuth ? [{ bearerAuth: [] }] : [],
        responses: {
          '200': { description: 'Successful response' },
          '401': { description: 'Unauthorized' },
          '500': { description: 'Internal server error' }
        }
      };
    });

    return {
      openapi: '3.0.0',
      info: {
        title: this.serviceName,
        version: this.version,
        description: this.metadata.description || ''
      },
      servers: [
        { url: `http://${this.host}:${this.servicePort}` }
      ],
      paths,
      components: {
        securitySchemes: {
          bearerAuth: {
            type: 'http',
            scheme: 'bearer'
          }
        }
      }
    };
  }

  /**
   * Find an available port starting from base port
   * @returns {Promise<number>} Available port
   */
  async findAvailablePort() {
    let currentPort = this.basePort;
    const MAX_PORT_SEARCH = 100;

    for (let i = 0; i < MAX_PORT_SEARCH; i++) {
      if (await isPortAvailable(currentPort)) {
        return currentPort;
      }
      console.log(`Port ${currentPort} in use, trying next...`);
      currentPort++;
    }
    throw new Error(
      `Could not find available port starting from ${this.basePort}`
    );
  }

  /**
   * Start the Express server and optionally register with registry
   * @returns {Promise<void>}
   */
  async start() {
    try {
      this.servicePort = await this.findAvailablePort();
      this.startTime = Date.now();

      this.server = this.app.listen(this.servicePort, async () => {
        console.log(`${this.serviceName} running on port ${this.servicePort}`);
        console.log(`Health: http://${this.host}:${this.servicePort}/health`);
        console.log(`API Docs: http://${this.host}:${this.servicePort}/api-docs`);

        if (this.registryUrl) {
          await this.register();
        }
      });

      this.server.on('error', (err) => {
        console.error(`Server error on port ${this.servicePort}:`, err.message);
        process.exit(1);
      });

    } catch (error) {
      console.error('Failed to start service:', error.message);
      process.exit(1);
    }
  }

  /**
   * Register service with registry server
   * @returns {Promise<void>}
   */
  async register() {
    console.log(`Registering ${this.serviceName} with registry...`);
    try {
      const response = await axios.post(`${this.registryUrl}/register`, {
        serviceName: this.serviceName,
        serviceType: this.serviceType,
        host: this.host,
        port: this.servicePort,
        version: this.version,
        capabilities: this.capabilities,
        metadata: this.metadata,
        endpoints: this.apiEndpoints.map(e => ({
          method: e.method,
          path: e.path
        }))
      });

      this.serviceId = response.data.serviceId || response.data.agentId;
      console.log(`Registered with Service ID: ${this.serviceId}`);
      this.startHeartbeats();
    } catch (error) {
      console.error('Service registration failed:', error.message);
      console.log('Service will continue without registry connection.');
    }
  }

  /**
   * Start periodic heartbeat to maintain registration
   */
  startHeartbeats() {
    this.heartbeatInterval = setInterval(async () => {
      try {
        await axios.post(`${this.registryUrl}/heartbeat`, {
          serviceId: this.serviceId,
          agentId: this.serviceId, // Support both naming conventions
          status: 'UP',
          metrics: {
            requestCount: this.requestCount,
            errorCount: this.errorCount,
            uptime: Date.now() - this.startTime
          }
        });
      } catch (error) {
        console.error(`Heartbeat failed: ${error.message}`);
      }
    }, 10000);
  }

  /**
   * Deregister from registry and shutdown
   * @returns {Promise<void>}
   */
  async shutdown() {
    console.log(`Shutting down ${this.serviceName}...`);
    
    if (this.heartbeatInterval) {
      clearInterval(this.heartbeatInterval);
    }

    if (this.serviceId && this.registryUrl) {
      try {
        await axios.post(`${this.registryUrl}/deregister`, {
          serviceId: this.serviceId,
          agentId: this.serviceId
        });
        console.log('Deregistration complete.');
      } catch (error) {
        console.error('Deregistration failed:', error.message);
      }
    }

    if (this.server) {
      this.server.close(() => {
        console.log('Server closed.');
      });
    }
  }

  /**
   * Setup graceful termination handlers
   */
  setupTerminationHandlers() {
    const shutdown = async () => {
      await this.shutdown();
      process.exit(0);
    };

    process.on('SIGINT', shutdown);
    process.on('SIGTERM', shutdown);
  }

  /**
   * Discover other services from registry
   * @param {Object} criteria - Search criteria
   * @returns {Promise<Array>} List of matching services
   */
  async discoverServices(criteria = {}) {
    if (!this.registryUrl) {
      console.warn('No registry URL configured for discovery.');
      return [];
    }

    try {
      const params = new URLSearchParams(criteria).toString();
      const response = await axios.get(
        `${this.registryUrl}/discover/all?${params}`
      );
      return response.data;
    } catch (error) {
      console.error('Service discovery failed:', error.message);
      return [];
    }
  }

  /**
   * Get the Express application instance for adding routes
   * @returns {express.Application}
   */
  get expressApp() {
    return this.app;
  }

  /**
   * Get service URL
   * @returns {string}
   */
  get serviceUrl() {
    return `http://${this.host}:${this.servicePort}`;
  }
}

export default RestApiClientAdapter;
export { RestApiClientAdapter, isPortAvailable, getLocalIpAddress };
