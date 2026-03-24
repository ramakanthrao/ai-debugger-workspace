# AI Prompt: Express.js API Server with EJS Templates

## Overview

Create a Node.js API server using Express.js and EJS templating engine. This server provides RESTful APIs for a business entity verification workflow, supporting task management, file uploads, user authentication, and e-signature functionality.

**Tech Stack:**
- Node.js 18+ (JavaScript - NO TypeScript)
- Express.js 4.x for API framework
- EJS for server-side templating
- LowDB (JSON-based database) for fast, robust data storage
- UUID for unique identifiers
- Multer for file uploads
- AJV for JSON schema validation
- Express-session for session management
- bcrypt for password hashing

**Schema Dependencies:**
- `person_definitions.json` - Person and entity data structures
- `person_definitions_bed.json` - Extended person definitions with ECN and accounts
- `task_schema.json` - Task object structure
- `task_list_api_schema.json` - Task list API response structure
- `form_object_schema.json` - Form submission structure
- `user_identity_schema.json` - User authentication data

**Code Quality Rules:**
- Max 120 characters per line
- Max 75 lines per function
- Max 250 lines per source file
- Follow SonarQube rules
- Use ESLint configuration

**IMPORTANT FOR AI AGENT:** Execute in small chunks to avoid response limit errors. Complete one section at a time.

---

## Project Setup

### Initialize Project

```bash
# Create project directory
mkdir entity-verification-api
cd entity-verification-api

# Initialize npm
npm init -y

# Install Express and core dependencies
npm install express ejs express-session
npm install lowdb@5 uuid bcryptjs
npm install multer ajv ajv-formats ajv-errors
npm install cors helmet morgan dotenv

# Install development tools
npm install --save-dev nodemon eslint jest supertest
npm install --save-dev eslint-config-airbnb-base eslint-plugin-import
```

### Project Structure

```
entity-verification-api/
├── public/
│   ├── css/
│   │   └── styles.css
│   ├── js/
│   │   └── app.js
│   └── uploads/           # Uploaded files storage
├── views/
│   ├── layouts/
│   │   └── main.ejs
│   ├── partials/
│   │   ├── header.ejs
│   │   └── footer.ejs
│   ├── login.ejs
│   ├── dashboard.ejs
│   ├── esign.ejs
│   └── error.ejs
├── src/
│   ├── config/
│   │   ├── database.js
│   │   ├── session.js
│   │   ├── constants.js
│   │   └── index.js
│   ├── schemas/
│   │   ├── person_definitions.json
│   │   ├── person_definitions_bed.json
│   │   ├── task_schema.json
│   │   ├── task_list_api_schema.json
│   │   ├── form_object_schema.json
│   │   ├── user_identity_schema.json
│   │   ├── validator.js
│   │   └── index.js
│   ├── middleware/
│   │   ├── auth.js
│   │   ├── errorHandler.js
│   │   ├── requestLogger.js
│   │   ├── validateRequest.js
│   │   └── index.js
│   ├── services/
│   │   ├── identityService.js
│   │   ├── taskService.js
│   │   ├── prefillService.js
│   │   ├── fileService.js
│   │   ├── registrationService.js
│   │   ├── esignService.js
│   │   └── index.js
│   ├── routes/
│   │   ├── authRoutes.js
│   │   ├── taskRoutes.js
│   │   ├── fileRoutes.js
│   │   ├── esignRoutes.js
│   │   ├── pageRoutes.js
│   │   ├── loggerRoutes.js
│   │   └── index.js
│   ├── controllers/
│   │   ├── authController.js
│   │   ├── taskController.js
│   │   ├── fileController.js
│   │   ├── esignController.js
│   │   ├── pageController.js
│   │   └── index.js
│   ├── utils/
│   │   ├── tokenUtils.js
│   │   ├── responseUtils.js
│   │   ├── fileUtils.js
│   │   └── index.js
│   ├── batch/
│   │   ├── userRegistrationBatch.js
│   │   └── index.js
│   └── app.js
├── data/
│   ├── db.json              # LowDB database file
│   ├── registration/        # Batch registration JSON files
│   │   └── sample_users.json
│   └── prefill/             # Prefill data by ECN
│       └── sample_prefill.json
├── logs/
│   └── app.log
├── tests/
│   ├── auth.test.js
│   ├── task.test.js
│   └── file.test.js
├── .env
├── .env.example
├── .eslintrc.js
├── jest.config.js
├── server.js
└── package.json
```

---

## Part 1: Configuration Files

### Task 1.1: Package.json

```json
{
  "name": "entity-verification-api",
  "version": "1.0.0",
  "description": "Express.js API server for entity verification workflow",
  "main": "server.js",
  "scripts": {
    "start": "node server.js",
    "dev": "nodemon server.js",
    "batch": "node src/batch/userRegistrationBatch.js",
    "test": "jest --coverage",
    "lint": "eslint src/**/*.js"
  },
  "keywords": ["express", "api", "entity-verification"],
  "author": "",
  "license": "ISC",
  "dependencies": {
    "ajv": "^8.12.0",
    "ajv-errors": "^3.0.0",
    "ajv-formats": "^2.1.1",
    "bcryptjs": "^2.4.3",
    "cors": "^2.8.5",
    "dotenv": "^16.3.1",
    "ejs": "^3.1.9",
    "express": "^4.18.2",
    "express-session": "^1.17.3",
    "helmet": "^7.1.0",
    "lowdb": "^5.1.0",
    "morgan": "^1.10.0",
    "multer": "^1.4.5-lts.1",
    "uuid": "^9.0.0"
  },
  "devDependencies": {
    "eslint": "^8.56.0",
    "eslint-config-airbnb-base": "^15.0.0",
    "eslint-plugin-import": "^2.29.1",
    "jest": "^29.7.0",
    "nodemon": "^3.0.2",
    "supertest": "^6.3.3"
  }
}
```

### Task 1.2: Environment Configuration

```bash
# .env.example
NODE_ENV=development
PORT=3000
SESSION_SECRET=your-super-secret-session-key-change-in-production
TOKEN_EXPIRY_HOURS=24
UPLOAD_DIR=./public/uploads
REGISTRATION_DIR=./data/registration
DB_PATH=./data/db.json
LOG_LEVEL=debug
```

```javascript
// src/config/index.js
require('dotenv').config();

const config = {
  env: process.env.NODE_ENV || 'development',
  port: parseInt(process.env.PORT, 10) || 3000,
  session: {
    secret: process.env.SESSION_SECRET || 'default-secret-change-me',
    maxAge: 24 * 60 * 60 * 1000 // 24 hours
  },
  token: {
    expiryHours: parseInt(process.env.TOKEN_EXPIRY_HOURS, 10) || 24
  },
  paths: {
    uploads: process.env.UPLOAD_DIR || './public/uploads',
    registration: process.env.REGISTRATION_DIR || './data/registration',
    database: process.env.DB_PATH || './data/db.json'
  },
  logging: {
    level: process.env.LOG_LEVEL || 'debug'
  }
};

module.exports = config;
```

### Task 1.3: ESLint Configuration

```javascript
// .eslintrc.js
module.exports = {
  env: {
    node: true,
    es2021: true,
    jest: true
  },
  extends: ['airbnb-base'],
  parserOptions: {
    ecmaVersion: 'latest',
    sourceType: 'module'
  },
  rules: {
    'max-len': ['error', { code: 120 }],
    'max-lines-per-function': ['error', { max: 75 }],
    'max-lines': ['error', { max: 250 }],
    'no-console': 'off',
    'comma-dangle': ['error', 'never'],
    'import/extensions': 'off'
  }
};
```

### Task 1.4: Constants

```javascript
// src/config/constants.js

/**
 * Task names and their execution order
 */
const TASK_NAMES = Object.freeze({
  UPDATE_ENTITY_FORM: 'UPDATE_ENTITY_FORM',
  UPLOAD_ENTITY_DOC: 'UPLOAD_ENTITY_DOC',
  UPDATE_CONTROL_FORM: 'UPDATE_CONTROL_FORM',
  UPLOAD_CONTROL_DOC: 'UPLOAD_CONTROL_DOC',
  UPDATE_BENEFICIAL_FORM: 'UPDATE_BENEFICIAL_FORM',
  UPLOAD_BENEFICIAL_DOC: 'UPLOAD_BENEFICIAL_DOC'
});

/**
 * Task execution order (after initial entity form)
 */
const TASK_ORDER = [
  TASK_NAMES.UPDATE_CONTROL_FORM,
  TASK_NAMES.UPLOAD_CONTROL_DOC,
  TASK_NAMES.UPDATE_BENEFICIAL_FORM,
  TASK_NAMES.UPLOAD_BENEFICIAL_DOC
];

/**
 * Mapping of task names to object_type in person schema
 */
const TASK_TO_OBJECT_TYPE = Object.freeze({
  [TASK_NAMES.UPDATE_ENTITY_FORM]: 'individual_and_legal_entity',
  [TASK_NAMES.UPDATE_CONTROL_FORM]: 'control_individual',
  [TASK_NAMES.UPDATE_BENEFICIAL_FORM]: 'beneficial_owner'
});

/**
 * Task states
 */
const TASK_STATES = Object.freeze({
  TODO: 'todo',
  DONE: 'done'
});

/**
 * User status values
 */
const USER_STATUS = Object.freeze({
  ACTIVE: 'active',
  SUSPENDED: 'suspended',
  PENDING: 'pending'
});

/**
 * Allowed file types for upload
 */
const ALLOWED_FILE_TYPES = Object.freeze({
  'application/pdf': 'pdf',
  'image/png': 'png',
  'image/jpeg': 'jpg'
});

const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB

/**
 * API response codes
 */
const RESPONSE_CODES = Object.freeze({
  SUCCESS: 'SUCCESS',
  CREATED: 'CREATED',
  BAD_REQUEST: 'BAD_REQUEST',
  UNAUTHORIZED: 'UNAUTHORIZED',
  FORBIDDEN: 'FORBIDDEN',
  NOT_FOUND: 'NOT_FOUND',
  VALIDATION_ERROR: 'VALIDATION_ERROR',
  INTERNAL_ERROR: 'INTERNAL_ERROR'
});

module.exports = {
  TASK_NAMES,
  TASK_ORDER,
  TASK_TO_OBJECT_TYPE,
  TASK_STATES,
  USER_STATUS,
  ALLOWED_FILE_TYPES,
  MAX_FILE_SIZE,
  RESPONSE_CODES
};
```

---

## Part 2: Database Setup (LowDB)

### Task 2.1: Database Configuration

```javascript
// src/config/database.js
const { Low } = require('lowdb');
const { JSONFile } = require('lowdb/node');
const path = require('path');
const { v4: uuidv4 } = require('uuid');
const config = require('./index');

/**
 * Default database structure based on schemas
 */
const defaultData = {
  users: [],           // user_identity_schema.json
  tasks: [],           // task_list_api_schema.json structure per user
  formData: [],        // form_object_schema.json - actual form data
  prefillData: [],     // Prefill data by ECN
  sessions: [],        // Active session tokens
  logs: []             // Application logs
};

let db = null;

/**
 * Initialize LowDB database
 * @returns {Promise<Low>} Database instance
 */
async function initDatabase() {
  const dbPath = path.resolve(config.paths.database);
  const adapter = new JSONFile(dbPath);
  db = new Low(adapter, defaultData);
  
  await db.read();
  
  // Initialize with defaults if empty
  if (!db.data) {
    db.data = defaultData;
    await db.write();
  }
  
  // Ensure all collections exist
  Object.keys(defaultData).forEach(key => {
    if (!db.data[key]) {
      db.data[key] = defaultData[key];
    }
  });
  
  await db.write();
  console.log('Database initialized successfully');
  
  return db;
}

/**
 * Get database instance
 * @returns {Low} Database instance
 */
function getDb() {
  if (!db) {
    throw new Error('Database not initialized. Call initDatabase() first.');
  }
  return db;
}

/**
 * Save database to disk
 */
async function saveDb() {
  if (db) {
    await db.write();
  }
}

/**
 * Generate a new UUID
 * @returns {string} UUID v4
 */
function generateId() {
  return uuidv4();
}

module.exports = {
  initDatabase,
  getDb,
  saveDb,
  generateId
};
```

### Task 2.2: Session Configuration

```javascript
// src/config/session.js
const session = require('express-session');
const config = require('./index');

/**
 * Configure express-session middleware
 */
const sessionConfig = session({
  secret: config.session.secret,
  resave: false,
  saveUninitialized: false,
  cookie: {
    secure: config.env === 'production',
    httpOnly: true,
    maxAge: config.session.maxAge
  },
  name: 'entity.sid'
});

module.exports = sessionConfig;
```

---

## Part 3: Schema Validation

### Task 3.1: AJV Validator Setup

```javascript
// src/schemas/validator.js
const Ajv = require('ajv');
const addFormats = require('ajv-formats');
const ajvErrors = require('ajv-errors');

const personDefinitions = require('./person_definitions.json');
const personDefinitionsBed = require('./person_definitions_bed.json');
const taskSchema = require('./task_schema.json');
const taskListApiSchema = require('./task_list_api_schema.json');
const formObjectSchema = require('./form_object_schema.json');
const userIdentitySchema = require('./user_identity_schema.json');

let ajvInstance = null;

/**
 * Create and configure AJV validator
 * @returns {Ajv} Configured AJV instance
 */
function createValidator() {
  const ajv = new Ajv({
    allErrors: true,
    verbose: true,
    strict: false,
    $data: true
  });
  
  addFormats(ajv);
  ajvErrors(ajv);
  
  // Register all schemas
  ajv.addSchema(personDefinitions, 'person_definitions.json');
  ajv.addSchema(personDefinitionsBed, 'person_definitions_bed.json');
  ajv.addSchema(taskSchema, 'task_schema.json');
  ajv.addSchema(taskListApiSchema, 'task_list_api_schema.json');
  ajv.addSchema(formObjectSchema, 'form_object_schema.json');
  ajv.addSchema(userIdentitySchema, 'user_identity_schema.json');
  
  return ajv;
}

/**
 * Get AJV validator instance (singleton)
 * @returns {Ajv} AJV instance
 */
function getValidator() {
  if (!ajvInstance) {
    ajvInstance = createValidator();
  }
  return ajvInstance;
}

/**
 * Validate data against a schema
 * @param {string} schemaId - Schema identifier
 * @param {Object} data - Data to validate
 * @returns {{ valid: boolean, errors: Array }}
 */
function validate(schemaId, data) {
  const ajv = getValidator();
  const validateFn = ajv.getSchema(schemaId);
  
  if (!validateFn) {
    return { valid: false, errors: [{ message: `Schema ${schemaId} not found` }] };
  }
  
  const valid = validateFn(data);
  return {
    valid,
    errors: valid ? [] : formatErrors(validateFn.errors)
  };
}

/**
 * Validate person/form data based on object_type
 * @param {Object} data - Form data with object_type
 * @returns {{ valid: boolean, errors: Array }}
 */
function validatePersonData(data) {
  return validate('person_definitions.json#/$defs/personObject', data);
}

/**
 * Validate user identity data
 * @param {Object} data - User data
 * @returns {{ valid: boolean, errors: Array }}
 */
function validateUserData(data) {
  return validate('user_identity_schema.json', data);
}

/**
 * Format AJV errors into user-friendly messages
 * @param {Array} errors - AJV error array
 * @returns {Array} Formatted errors
 */
function formatErrors(errors) {
  if (!errors) return [];
  
  return errors.map(err => ({
    field: err.instancePath.replace(/^\//, '').replace(/\//g, '.') || err.params?.missingProperty,
    message: err.message,
    keyword: err.keyword
  }));
}

module.exports = {
  getValidator,
  validate,
  validatePersonData,
  validateUserData,
  formatErrors
};
```

### Task 3.2: Schemas Index

```javascript
// src/schemas/index.js
module.exports = {
  personDefinitions: require('./person_definitions.json'),
  personDefinitionsBed: require('./person_definitions_bed.json'),
  taskSchema: require('./task_schema.json'),
  taskListApiSchema: require('./task_list_api_schema.json'),
  formObjectSchema: require('./form_object_schema.json'),
  userIdentitySchema: require('./user_identity_schema.json'),
  validator: require('./validator')
};
```

---

## Part 4: Utility Functions

### Task 4.1: Token Utilities

```javascript
// src/utils/tokenUtils.js
const { v4: uuidv4 } = require('uuid');
const { getDb, saveDb } = require('../config/database');
const config = require('../config');

/**
 * Generate a new session token
 * @param {string} userId - User ID to associate with token
 * @returns {Promise<string>} Generated token
 */
async function generateToken(userId) {
  const token = uuidv4();
  const expiresAt = new Date();
  expiresAt.setHours(expiresAt.getHours() + config.token.expiryHours);
  
  const db = getDb();
  
  // Remove any existing tokens for this user
  db.data.sessions = db.data.sessions.filter(s => s.userId !== userId);
  
  // Add new token
  db.data.sessions.push({
    token,
    userId,
    createdAt: new Date().toISOString(),
    expiresAt: expiresAt.toISOString()
  });
  
  await saveDb();
  return token;
}

/**
 * Validate a session token
 * @param {string} token - Token to validate
 * @returns {Promise<Object|null>} Session data or null if invalid
 */
async function validateToken(token) {
  if (!token) return null;
  
  const db = getDb();
  const session = db.data.sessions.find(s => s.token === token);
  
  if (!session) return null;
  
  // Check expiry
  if (new Date(session.expiresAt) < new Date()) {
    // Remove expired token
    db.data.sessions = db.data.sessions.filter(s => s.token !== token);
    await saveDb();
    return null;
  }
  
  return session;
}

/**
 * Invalidate/remove a token
 * @param {string} token - Token to invalidate
 */
async function invalidateToken(token) {
  const db = getDb();
  db.data.sessions = db.data.sessions.filter(s => s.token !== token);
  await saveDb();
}

/**
 * Get user ID from token
 * @param {string} token - Session token
 * @returns {Promise<string|null>} User ID or null
 */
async function getUserIdFromToken(token) {
  const session = await validateToken(token);
  return session ? session.userId : null;
}

module.exports = {
  generateToken,
  validateToken,
  invalidateToken,
  getUserIdFromToken
};
```

### Task 4.2: Response Utilities

```javascript
// src/utils/responseUtils.js
const { RESPONSE_CODES } = require('../config/constants');

/**
 * Send success response
 * @param {Response} res - Express response object
 * @param {Object} data - Response data
 * @param {string} message - Success message
 * @param {number} statusCode - HTTP status code
 */
function sendSuccess(res, data = null, message = 'Success', statusCode = 200) {
  res.status(statusCode).json({
    success: true,
    code: statusCode === 201 ? RESPONSE_CODES.CREATED : RESPONSE_CODES.SUCCESS,
    message,
    data,
    timestamp: new Date().toISOString()
  });
}

/**
 * Send error response
 * @param {Response} res - Express response object
 * @param {string} message - Error message
 * @param {number} statusCode - HTTP status code
 * @param {string} code - Error code
 * @param {Array} errors - Validation errors
 */
function sendError(res, message, statusCode = 500, code = null, errors = null) {
  const errorCode = code || getErrorCode(statusCode);
  
  res.status(statusCode).json({
    success: false,
    code: errorCode,
    message,
    errors,
    timestamp: new Date().toISOString()
  });
}

/**
 * Get error code from status code
 * @param {number} statusCode - HTTP status code
 * @returns {string} Error code
 */
function getErrorCode(statusCode) {
  const codeMap = {
    400: RESPONSE_CODES.BAD_REQUEST,
    401: RESPONSE_CODES.UNAUTHORIZED,
    403: RESPONSE_CODES.FORBIDDEN,
    404: RESPONSE_CODES.NOT_FOUND,
    422: RESPONSE_CODES.VALIDATION_ERROR
  };
  return codeMap[statusCode] || RESPONSE_CODES.INTERNAL_ERROR;
}

module.exports = {
  sendSuccess,
  sendError
};
```

### Task 4.3: File Utilities

```javascript
// src/utils/fileUtils.js
const path = require('path');
const fs = require('fs').promises;
const { v4: uuidv4 } = require('uuid');
const config = require('../config');
const { ALLOWED_FILE_TYPES } = require('../config/constants');

/**
 * Ensure upload directory exists
 */
async function ensureUploadDir() {
  const uploadPath = path.resolve(config.paths.uploads);
  try {
    await fs.access(uploadPath);
  } catch {
    await fs.mkdir(uploadPath, { recursive: true });
  }
}

/**
 * Generate unique filename
 * @param {string} originalName - Original file name
 * @returns {string} Unique filename
 */
function generateFileName(originalName) {
  const ext = path.extname(originalName).toLowerCase();
  return `${uuidv4()}${ext}`;
}

/**
 * Validate file type
 * @param {string} mimetype - File MIME type
 * @returns {boolean} Is valid file type
 */
function isValidFileType(mimetype) {
  return Object.keys(ALLOWED_FILE_TYPES).includes(mimetype);
}

/**
 * Get file extension from MIME type
 * @param {string} mimetype - File MIME type
 * @returns {string} File extension
 */
function getExtensionFromMime(mimetype) {
  return ALLOWED_FILE_TYPES[mimetype] || 'bin';
}

/**
 * Delete file from disk
 * @param {string} filename - File name to delete
 */
async function deleteFile(filename) {
  const filePath = path.join(config.paths.uploads, filename);
  try {
    await fs.unlink(filePath);
  } catch (err) {
    console.error(`Failed to delete file ${filename}:`, err.message);
  }
}

/**
 * Get file metadata
 * @param {string} filename - File name
 * @returns {Promise<Object|null>} File stats or null
 */
async function getFileStats(filename) {
  const filePath = path.join(config.paths.uploads, filename);
  try {
    const stats = await fs.stat(filePath);
    return {
      size: stats.size,
      createdAt: stats.birthtime,
      modifiedAt: stats.mtime
    };
  } catch {
    return null;
  }
}

module.exports = {
  ensureUploadDir,
  generateFileName,
  isValidFileType,
  getExtensionFromMime,
  deleteFile,
  getFileStats
};
```

---

## Part 5: Middleware

### Task 5.1: Authentication Middleware

```javascript
// src/middleware/auth.js
const { validateToken, getUserIdFromToken } = require('../utils/tokenUtils');
const { sendError } = require('../utils/responseUtils');
const { getDb } = require('../config/database');

/**
 * Middleware to verify session token from header or session
 */
async function requireAuth(req, res, next) {
  try {
    // Check for token in Authorization header or session
    const authHeader = req.headers.authorization;
    let token = null;
    
    if (authHeader && authHeader.startsWith('Bearer ')) {
      token = authHeader.substring(7);
    } else if (req.session && req.session.token) {
      token = req.session.token;
    }
    
    if (!token) {
      return sendError(res, 'Authentication required', 401);
    }
    
    const session = await validateToken(token);
    if (!session) {
      return sendError(res, 'Invalid or expired token', 401);
    }
    
    // Attach user info to request
    const db = getDb();
    const user = db.data.users.find(u => u.user_id === session.userId);
    
    if (!user) {
      return sendError(res, 'User not found', 401);
    }
    
    if (user.status !== 'active') {
      return sendError(res, 'User account is not active', 403);
    }
    
    req.user = user;
    req.token = token;
    next();
  } catch (error) {
    console.error('Auth middleware error:', error);
    sendError(res, 'Authentication failed', 500);
  }
}

/**
 * Optional auth - attaches user if token present but doesn't require it
 */
async function optionalAuth(req, res, next) {
  try {
    const authHeader = req.headers.authorization;
    let token = null;
    
    if (authHeader && authHeader.startsWith('Bearer ')) {
      token = authHeader.substring(7);
    } else if (req.session && req.session.token) {
      token = req.session.token;
    }
    
    if (token) {
      const userId = await getUserIdFromToken(token);
      if (userId) {
        const db = getDb();
        req.user = db.data.users.find(u => u.user_id === userId);
        req.token = token;
      }
    }
    
    next();
  } catch (error) {
    next();
  }
}

module.exports = { requireAuth, optionalAuth };
```

### Task 5.2: Request Validation Middleware

```javascript
// src/middleware/validateRequest.js
const { sendError } = require('../utils/responseUtils');
const { validatePersonData } = require('../schemas/validator');

/**
 * Create validation middleware for a specific schema
 * @param {Function} validatorFn - Validation function
 * @returns {Function} Express middleware
 */
function createValidator(validatorFn) {
  return (req, res, next) => {
    const result = validatorFn(req.body);
    
    if (!result.valid) {
      return sendError(
        res,
        'Validation failed',
        422,
        'VALIDATION_ERROR',
        result.errors
      );
    }
    
    next();
  };
}

/**
 * Validate form submission data
 */
const validateFormData = (req, res, next) => {
  const { form_data } = req.body;
  
  if (!form_data) {
    return sendError(res, 'form_data is required', 400);
  }
  
  const result = validatePersonData(form_data);
  
  if (!result.valid) {
    return sendError(
      res,
      'Form data validation failed',
      422,
      'VALIDATION_ERROR',
      result.errors
    );
  }
  
  next();
};

module.exports = {
  createValidator,
  validateFormData
};
```

### Task 5.3: Error Handler Middleware

```javascript
// src/middleware/errorHandler.js
const { sendError } = require('../utils/responseUtils');

/**
 * Global error handler middleware
 */
function errorHandler(err, req, res, next) {
  console.error('Error:', err);
  
  // Multer errors
  if (err.code === 'LIMIT_FILE_SIZE') {
    return sendError(res, 'File size exceeds limit', 400);
  }
  
  if (err.code === 'LIMIT_UNEXPECTED_FILE') {
    return sendError(res, 'Unexpected file field', 400);
  }
  
  // Validation errors
  if (err.name === 'ValidationError') {
    return sendError(res, err.message, 422, 'VALIDATION_ERROR');
  }
  
  // Default error
  const statusCode = err.statusCode || 500;
  const message = err.message || 'Internal server error';
  
  sendError(res, message, statusCode);
}

/**
 * 404 Not Found handler
 */
function notFoundHandler(req, res) {
  sendError(res, `Route ${req.method} ${req.path} not found`, 404);
}

module.exports = { errorHandler, notFoundHandler };
```

### Task 5.4: Request Logger Middleware

```javascript
// src/middleware/requestLogger.js
const { getDb, saveDb } = require('../config/database');

/**
 * Log API requests to database
 */
async function logRequest(req, res, next) {
  const startTime = Date.now();
  
  // Capture response finish
  res.on('finish', async () => {
    const duration = Date.now() - startTime;
    
    const logEntry = {
      timestamp: new Date().toISOString(),
      method: req.method,
      path: req.path,
      query: req.query,
      userId: req.user?.user_id || null,
      statusCode: res.statusCode,
      duration,
      userAgent: req.headers['user-agent']
    };
    
    try {
      const db = getDb();
      db.data.logs.push(logEntry);
      
      // Keep only last 1000 logs
      if (db.data.logs.length > 1000) {
        db.data.logs = db.data.logs.slice(-1000);
      }
      
      await saveDb();
    } catch (error) {
      console.error('Failed to log request:', error);
    }
  });
  
  next();
}

module.exports = { logRequest };
```

### Task 5.5: Middleware Index

```javascript
// src/middleware/index.js
module.exports = {
  ...require('./auth'),
  ...require('./validateRequest'),
  ...require('./errorHandler'),
  ...require('./requestLogger')
};
```

---

## Part 6: Services

### Task 6.1: Identity Service

```javascript
// src/services/identityService.js
const bcrypt = require('bcryptjs');
const { getDb, saveDb, generateId } = require('../config/database');
const { generateToken, invalidateToken } = require('../utils/tokenUtils');
const { USER_STATUS } = require('../config/constants');

/**
 * Authenticate user with email and password
 * @param {string} email - User email
 * @param {string} password - User password
 * @returns {Promise<Object>} Auth result with token
 */
async function authenticate(email, password) {
  const db = getDb();
  
  const user = db.data.users.find(
    u => u.email.toLowerCase() === email.toLowerCase()
  );
  
  if (!user) {
    throw new Error('Invalid email or password');
  }
  
  if (user.status !== USER_STATUS.ACTIVE) {
    throw new Error('User account is not active');
  }
  
  const isValidPassword = await bcrypt.compare(password, user.password_hash);
  if (!isValidPassword) {
    throw new Error('Invalid email or password');
  }
  
  // Update last login
  user.last_login_at = new Date().toISOString();
  await saveDb();
  
  // Generate session token
  const token = await generateToken(user.user_id);
  
  return {
    token,
    user: sanitizeUser(user)
  };
}

/**
 * Logout user by invalidating token
 * @param {string} token - Session token
 */
async function logout(token) {
  await invalidateToken(token);
}

/**
 * Get user by ID
 * @param {string} userId - User ID
 * @returns {Object|null} User object or null
 */
function getUserById(userId) {
  const db = getDb();
  const user = db.data.users.find(u => u.user_id === userId);
  return user ? sanitizeUser(user) : null;
}

/**
 * Get user by email
 * @param {string} email - User email
 * @returns {Object|null} User object or null
 */
function getUserByEmail(email) {
  const db = getDb();
  const user = db.data.users.find(
    u => u.email.toLowerCase() === email.toLowerCase()
  );
  return user ? sanitizeUser(user) : null;
}

/**
 * Create new user (internal use by registration batch)
 * @param {Object} userData - User data
 * @returns {Promise<Object>} Created user
 */
async function createUser(userData) {
  const db = getDb();
  
  // Check if user already exists
  const existing = db.data.users.find(
    u => u.email.toLowerCase() === userData.email.toLowerCase()
  );
  
  if (existing) {
    throw new Error('User with this email already exists');
  }
  
  const passwordHash = await bcrypt.hash(userData.password, 10);
  
  const newUser = {
    user_id: generateId(),
    email: userData.email,
    password_hash: passwordHash,
    status: USER_STATUS.ACTIVE,
    ecn: userData.ecn,
    created_at: new Date().toISOString(),
    last_login_at: null
  };
  
  db.data.users.push(newUser);
  await saveDb();
  
  return sanitizeUser(newUser);
}

/**
 * Remove sensitive fields from user object
 * @param {Object} user - User object
 * @returns {Object} Sanitized user
 */
function sanitizeUser(user) {
  const { password_hash, ...safeUser } = user;
  return safeUser;
}

module.exports = {
  authenticate,
  logout,
  getUserById,
  getUserByEmail,
  createUser,
  sanitizeUser
};
```

### Task 6.2: Prefill Service

```javascript
// src/services/prefillService.js
const { getDb } = require('../config/database');

/**
 * Get prefill data by ECN (Enterprise Customer Number)
 * Returns entity, individual, control_individual, and beneficial_owner data
 * @param {string} ecn - Enterprise Customer Number
 * @returns {Object|null} Prefill data
 */
function getPrefillByEcn(ecn) {
  const db = getDb();
  
  // Find prefill data for this ECN
  const prefillRecord = db.data.prefillData.find(
    p => p.ecn?.ecn_value === ecn
  );
  
  if (!prefillRecord) {
    return null;
  }
  
  return prefillRecord;
}

/**
 * Get specific object type data from prefill
 * @param {string} ecn - Enterprise Customer Number
 * @param {string} objectType - Object type (individual_and_legal_entity, etc.)
 * @returns {Object|null} Object data
 */
function getPrefillByObjectType(ecn, objectType) {
  const prefillData = getPrefillByEcn(ecn);
  
  if (!prefillData) {
    return null;
  }
  
  // For individual_and_legal_entity, return the main person object
  if (objectType === 'individual_and_legal_entity') {
    return filterByObjectType(prefillData, objectType);
  }
  
  // For control_individual, it's the main person (who has login)
  if (objectType === 'control_individual') {
    return filterByObjectType(prefillData, objectType);
  }
  
  // For beneficial_owner, check related_parties
  if (objectType === 'beneficial_owner') {
    return getBeneficialOwners(prefillData);
  }
  
  return null;
}

/**
 * Filter data to return only relevant object_type fields
 * @param {Object} data - Full prefill data
 * @param {string} objectType - Object type to filter
 * @returns {Object} Filtered data
 */
function filterByObjectType(data, objectType) {
  if (!data) return null;
  
  // Return data with object_type set
  return {
    ...data,
    object_type: objectType
  };
}

/**
 * Get beneficial owners from related_parties
 * @param {Object} prefillData - Prefill data
 * @returns {Array} Beneficial owners
 */
function getBeneficialOwners(prefillData) {
  if (!prefillData.related_parties) {
    return [];
  }
  
  return prefillData.related_parties.filter(
    party => party.object_type === 'beneficial_owner'
  );
}

/**
 * Store prefill data for an ECN
 * @param {string} ecn - Enterprise Customer Number
 * @param {Object} data - Prefill data
 */
async function storePrefillData(ecn, data) {
  const db = getDb();
  const { saveDb } = require('../config/database');
  
  // Remove existing prefill for this ECN
  db.data.prefillData = db.data.prefillData.filter(
    p => p.ecn?.ecn_value !== ecn
  );
  
  // Add new prefill data
  db.data.prefillData.push({
    ...data,
    ecn: { ecn_value: ecn, status: 'active' }
  });
  
  await saveDb();
}

module.exports = {
  getPrefillByEcn,
  getPrefillByObjectType,
  getBeneficialOwners,
  storePrefillData
};
```

### Task 6.3: Task Service

```javascript
// src/services/taskService.js
const { getDb, saveDb, generateId } = require('../config/database');
const { TASK_TYPES, TASK_STATUS, OBJECT_TYPES } = require('../config/constants');

/**
 * Task workflow order - defines the sequence of tasks
 */
const TASK_WORKFLOW_ORDER = [
  TASK_TYPES.UPDATE_ENTITY_FORM,
  TASK_TYPES.UPLOAD_ENTITY_DOC,
  TASK_TYPES.UPDATE_CONTROL_FORM,
  TASK_TYPES.UPLOAD_CONTROL_DOC,
  TASK_TYPES.UPDATE_BENEFICIAL_FORM,
  TASK_TYPES.UPLOAD_BENEFICIAL_DOC
];

/**
 * Maps task types to their corresponding object types
 */
const TASK_TO_OBJECT_TYPE = {
  [TASK_TYPES.UPDATE_ENTITY_FORM]: OBJECT_TYPES.INDIVIDUAL_AND_LEGAL_ENTITY,
  [TASK_TYPES.UPLOAD_ENTITY_DOC]: OBJECT_TYPES.INDIVIDUAL_AND_LEGAL_ENTITY,
  [TASK_TYPES.UPDATE_CONTROL_FORM]: OBJECT_TYPES.CONTROL_INDIVIDUAL,
  [TASK_TYPES.UPLOAD_CONTROL_DOC]: OBJECT_TYPES.CONTROL_INDIVIDUAL,
  [TASK_TYPES.UPDATE_BENEFICIAL_FORM]: OBJECT_TYPES.BENEFICIAL_OWNER,
  [TASK_TYPES.UPLOAD_BENEFICIAL_DOC]: OBJECT_TYPES.BENEFICIAL_OWNER
};

/**
 * Get all tasks for a user
 * @param {string} userId - User ID
 * @returns {Array} User's tasks
 */
function getTasksForUser(userId) {
  const db = getDb();
  return db.data.tasks.filter(t => t.user_id === userId);
}

/**
 * Get tasks for user by ECN
 * @param {string} ecn - Enterprise Customer Number
 * @returns {Array} Tasks for ECN
 */
function getTasksByEcn(ecn) {
  const db = getDb();
  return db.data.tasks.filter(t => t.ecn === ecn);
}

/**
 * Get current active task for user
 * @param {string} userId - User ID
 * @returns {Object|null} Current task
 */
function getCurrentTask(userId) {
  const tasks = getTasksForUser(userId);
  
  // Find in-progress task first
  let current = tasks.find(t => t.status === TASK_STATUS.IN_PROGRESS);
  
  if (!current) {
    // Find first pending task in workflow order
    for (const taskType of TASK_WORKFLOW_ORDER) {
      current = tasks.find(
        t => t.task_type === taskType && t.status === TASK_STATUS.PENDING
      );
      if (current) break;
    }
  }
  
  return current || null;
}

/**
 * Get task by ID
 * @param {string} taskId - Task ID
 * @returns {Object|null} Task
 */
function getTaskById(taskId) {
  const db = getDb();
  return db.data.tasks.find(t => t.task_id === taskId) || null;
}

/**
 * Create initial tasks for a user based on workflow
 * @param {string} userId - User ID
 * @param {string} ecn - Enterprise Customer Number
 * @returns {Promise<Array>} Created tasks
 */
async function createInitialTasks(userId, ecn) {
  const db = getDb();
  const existingTasks = getTasksByEcn(ecn);
  
  if (existingTasks.length > 0) {
    return existingTasks;
  }
  
  const now = new Date().toISOString();
  const tasks = [];
  
  // Create tasks in workflow order
  TASK_WORKFLOW_ORDER.forEach((taskType, index) => {
    const task = {
      task_id: generateId(),
      user_id: userId,
      ecn,
      task_type: taskType,
      object_type: TASK_TO_OBJECT_TYPE[taskType],
      status: index === 0 ? TASK_STATUS.PENDING : TASK_STATUS.LOCKED,
      form_data: null,
      documents: [],
      created_at: now,
      updated_at: now
    };
    tasks.push(task);
  });
  
  db.data.tasks.push(...tasks);
  await saveDb();
  
  return tasks;
}

/**
 * Update task status
 * @param {string} taskId - Task ID
 * @param {string} status - New status
 * @returns {Promise<Object>} Updated task
 */
async function updateTaskStatus(taskId, status) {
  const db = getDb();
  const task = db.data.tasks.find(t => t.task_id === taskId);
  
  if (!task) {
    throw new Error('Task not found');
  }
  
  task.status = status;
  task.updated_at = new Date().toISOString();
  
  await saveDb();
  return task;
}

/**
 * Submit form data for a task
 * @param {string} taskId - Task ID
 * @param {Object} formData - Form data
 * @returns {Promise<Object>} Updated task
 */
async function submitFormData(taskId, formData) {
  const db = getDb();
  const task = db.data.tasks.find(t => t.task_id === taskId);
  
  if (!task) {
    throw new Error('Task not found');
  }
  
  if (task.status === TASK_STATUS.COMPLETED) {
    throw new Error('Cannot update completed task');
  }
  
  if (task.status === TASK_STATUS.LOCKED) {
    throw new Error('Task is locked');
  }
  
  task.form_data = formData;
  task.status = TASK_STATUS.IN_PROGRESS;
  task.updated_at = new Date().toISOString();
  
  await saveDb();
  return task;
}

/**
 * Complete a task and unlock next task
 * @param {string} taskId - Task ID
 * @param {boolean} addMoreBo - Whether to add more beneficial owners
 * @returns {Promise<Object>} Result with next task info
 */
async function completeTask(taskId, addMoreBo = false) {
  const db = getDb();
  const task = db.data.tasks.find(t => t.task_id === taskId);
  
  if (!task) {
    throw new Error('Task not found');
  }
  
  // Mark current task as completed
  task.status = TASK_STATUS.COMPLETED;
  task.completed_at = new Date().toISOString();
  task.updated_at = new Date().toISOString();
  
  const userTasks = getTasksForUser(task.user_id);
  let nextTask = null;
  
  // Handle add_more_bo loop
  if (addMoreBo && task.task_type === TASK_TYPES.UPLOAD_BENEFICIAL_DOC) {
    // Create new BO tasks
    const boFormTask = {
      task_id: generateId(),
      user_id: task.user_id,
      ecn: task.ecn,
      task_type: TASK_TYPES.UPDATE_BENEFICIAL_FORM,
      object_type: OBJECT_TYPES.BENEFICIAL_OWNER,
      status: TASK_STATUS.PENDING,
      form_data: null,
      documents: [],
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    };
    
    const boDocTask = {
      task_id: generateId(),
      user_id: task.user_id,
      ecn: task.ecn,
      task_type: TASK_TYPES.UPLOAD_BENEFICIAL_DOC,
      object_type: OBJECT_TYPES.BENEFICIAL_OWNER,
      status: TASK_STATUS.LOCKED,
      form_data: null,
      documents: [],
      created_at: new Date().toISOString(),
      updated_at: new Date().toISOString()
    };
    
    db.data.tasks.push(boFormTask, boDocTask);
    nextTask = boFormTask;
  } else {
    // Find and unlock next task in sequence
    const currentIndex = TASK_WORKFLOW_ORDER.indexOf(task.task_type);
    
    if (currentIndex < TASK_WORKFLOW_ORDER.length - 1) {
      const nextTaskType = TASK_WORKFLOW_ORDER[currentIndex + 1];
      nextTask = userTasks.find(
        t => t.task_type === nextTaskType && t.status === TASK_STATUS.LOCKED
      );
      
      if (nextTask) {
        nextTask.status = TASK_STATUS.PENDING;
        nextTask.updated_at = new Date().toISOString();
      }
    }
  }
  
  await saveDb();
  
  return {
    completedTask: task,
    nextTask,
    workflowComplete: !nextTask
  };
}

/**
 * Add document to task
 * @param {string} taskId - Task ID
 * @param {Object} document - Document info
 * @returns {Promise<Object>} Updated task
 */
async function addDocumentToTask(taskId, document) {
  const db = getDb();
  const task = db.data.tasks.find(t => t.task_id === taskId);
  
  if (!task) {
    throw new Error('Task not found');
  }
  
  if (!task.documents) {
    task.documents = [];
  }
  
  task.documents.push({
    ...document,
    uploaded_at: new Date().toISOString()
  });
  
  task.updated_at = new Date().toISOString();
  
  await saveDb();
  return task;
}

/**
 * Remove document from task
 * @param {string} taskId - Task ID
 * @param {string} documentId - Document ID
 * @returns {Promise<Object>} Updated task
 */
async function removeDocumentFromTask(taskId, documentId) {
  const db = getDb();
  const task = db.data.tasks.find(t => t.task_id === taskId);
  
  if (!task) {
    throw new Error('Task not found');
  }
  
  task.documents = task.documents.filter(d => d.document_id !== documentId);
  task.updated_at = new Date().toISOString();
  
  await saveDb();
  return task;
}

module.exports = {
  TASK_WORKFLOW_ORDER,
  TASK_TO_OBJECT_TYPE,
  getTasksForUser,
  getTasksByEcn,
  getCurrentTask,
  getTaskById,
  createInitialTasks,
  updateTaskStatus,
  submitFormData,
  completeTask,
  addDocumentToTask,
  removeDocumentFromTask
};
```

### Task 6.4: File Service

```javascript
// src/services/fileService.js
const fs = require('fs').promises;
const path = require('path');
const { getDb, saveDb, generateId } = require('../config/database');
const { 
  ensureUploadDir, 
  generateFileName, 
  isValidFileType,
  deleteFile: deleteFileFromDisk,
  getFileStats 
} = require('../utils/fileUtils');

/**
 * Save uploaded file and create database record
 * @param {Object} file - Multer file object
 * @param {string} userId - User ID
 * @param {string} taskId - Associated task ID (optional)
 * @returns {Promise<Object>} File record
 */
async function saveFile(file, userId, taskId = null) {
  const db = getDb();
  
  // Validate file type
  if (!isValidFileType(file.mimetype)) {
    throw new Error('Invalid file type. Only PDF, PNG, and JPG are allowed.');
  }
  
  // Ensure upload directory exists
  const uploadDir = await ensureUploadDir();
  
  // Generate unique filename
  const filename = generateFileName(file.originalname, file.mimetype);
  const filePath = path.join(uploadDir, filename);
  
  // Move/save file to upload directory
  await fs.writeFile(filePath, file.buffer);
  
  // Create database record
  const fileRecord = {
    file_id: generateId(),
    user_id: userId,
    task_id: taskId,
    original_name: file.originalname,
    stored_name: filename,
    mime_type: file.mimetype,
    size: file.size,
    path: filePath,
    uploaded_at: new Date().toISOString()
  };
  
  db.data.files.push(fileRecord);
  await saveDb();
  
  return fileRecord;
}

/**
 * Get file by ID
 * @param {string} fileId - File ID
 * @returns {Object|null} File record
 */
function getFileById(fileId) {
  const db = getDb();
  return db.data.files.find(f => f.file_id === fileId) || null;
}

/**
 * Get files for user
 * @param {string} userId - User ID
 * @returns {Array} User's files
 */
function getFilesForUser(userId) {
  const db = getDb();
  return db.data.files.filter(f => f.user_id === userId);
}

/**
 * Get files for task
 * @param {string} taskId - Task ID
 * @returns {Array} Task's files
 */
function getFilesForTask(taskId) {
  const db = getDb();
  return db.data.files.filter(f => f.task_id === taskId);
}

/**
 * Delete file by ID
 * @param {string} fileId - File ID
 * @param {string} userId - User ID (for authorization)
 * @returns {Promise<boolean>} Success status
 */
async function deleteFileById(fileId, userId) {
  const db = getDb();
  const fileIndex = db.data.files.findIndex(
    f => f.file_id === fileId && f.user_id === userId
  );
  
  if (fileIndex === -1) {
    throw new Error('File not found');
  }
  
  const file = db.data.files[fileIndex];
  
  // Delete from disk
  await deleteFileFromDisk(file.path);
  
  // Remove from database
  db.data.files.splice(fileIndex, 1);
  await saveDb();
  
  return true;
}

/**
 * Get file buffer for download
 * @param {string} fileId - File ID
 * @returns {Promise<Object>} File data with buffer
 */
async function getFileBuffer(fileId) {
  const file = getFileById(fileId);
  
  if (!file) {
    throw new Error('File not found');
  }
  
  const stats = await getFileStats(file.path);
  if (!stats) {
    throw new Error('File not found on disk');
  }
  
  const buffer = await fs.readFile(file.path);
  
  return {
    ...file,
    buffer
  };
}

module.exports = {
  saveFile,
  getFileById,
  getFilesForUser,
  getFilesForTask,
  deleteFileById,
  getFileBuffer
};
```

### Task 6.5: Batch Registration Service

```javascript
// src/services/batchRegistrationService.js
const fs = require('fs').promises;
const path = require('path');
const { createUser } = require('./identityService');
const { storePrefillData } = require('./prefillService');
const { createInitialTasks } = require('./taskService');

/**
 * Process batch registration from JSON file
 * @param {string} filePath - Path to JSON file
 * @returns {Promise<Object>} Processing results
 */
async function processBatchRegistration(filePath) {
  const results = {
    total: 0,
    success: 0,
    failed: 0,
    errors: []
  };
  
  try {
    const fileContent = await fs.readFile(filePath, 'utf-8');
    const registrations = JSON.parse(fileContent);
    
    if (!Array.isArray(registrations)) {
      throw new Error('Registration file must contain an array');
    }
    
    results.total = registrations.length;
    
    for (const registration of registrations) {
      try {
        await processRegistration(registration);
        results.success++;
      } catch (error) {
        results.failed++;
        results.errors.push({
          email: registration.email,
          error: error.message
        });
      }
    }
  } catch (error) {
    throw new Error(`Failed to process registration file: ${error.message}`);
  }
  
  return results;
}

/**
 * Process single registration
 * @param {Object} registration - Registration data
 */
async function processRegistration(registration) {
  const { email, password, ecn, prefill_data } = registration;
  
  // Validate required fields
  if (!email || !password || !ecn) {
    throw new Error('Missing required fields: email, password, ecn');
  }
  
  // Create user
  const user = await createUser({ email, password, ecn });
  
  // Store prefill data if provided
  if (prefill_data) {
    await storePrefillData(ecn, prefill_data);
  }
  
  // Create initial tasks for user
  await createInitialTasks(user.user_id, ecn);
  
  return user;
}

/**
 * Load and validate registration file
 * @param {string} filename - Registration filename
 * @returns {Promise<Array>} Registration data
 */
async function loadRegistrationFile(filename) {
  const registrationDir = path.join(process.cwd(), 'data', 'registrations');
  const filePath = path.join(registrationDir, filename);
  
  try {
    const content = await fs.readFile(filePath, 'utf-8');
    const data = JSON.parse(content);
    return data;
  } catch (error) {
    throw new Error(`Failed to load registration file: ${error.message}`);
  }
}

/**
 * List available registration files
 * @returns {Promise<Array>} List of filenames
 */
async function listRegistrationFiles() {
  const registrationDir = path.join(process.cwd(), 'data', 'registrations');
  
  try {
    await fs.mkdir(registrationDir, { recursive: true });
    const files = await fs.readdir(registrationDir);
    return files.filter(f => f.endsWith('.json'));
  } catch (error) {
    return [];
  }
}

module.exports = {
  processBatchRegistration,
  processRegistration,
  loadRegistrationFile,
  listRegistrationFiles
};
```

### Task 6.6: E-Sign Service

```javascript
// src/services/esignService.js
const { getDb, saveDb, generateId } = require('../config/database');
const { ESIGN_STATUS } = require('../config/constants');

/**
 * Create e-signature request
 * @param {string} userId - User ID
 * @param {string} ecn - ECN
 * @param {Object} signatureData - Signature data
 * @returns {Promise<Object>} Signature record
 */
async function createSignatureRequest(userId, ecn, signatureData) {
  const db = getDb();
  
  const request = {
    signature_id: generateId(),
    user_id: userId,
    ecn,
    status: ESIGN_STATUS.PENDING,
    document_ids: signatureData.document_ids || [],
    signer_name: signatureData.signer_name,
    signer_title: signatureData.signer_title,
    created_at: new Date().toISOString(),
    signed_at: null,
    signature_data: null
  };
  
  db.data.signatures.push(request);
  await saveDb();
  
  return request;
}

/**
 * Get signature request by ID
 * @param {string} signatureId - Signature ID
 * @returns {Object|null} Signature record
 */
function getSignatureById(signatureId) {
  const db = getDb();
  return db.data.signatures.find(s => s.signature_id === signatureId) || null;
}

/**
 * Get all signature requests for user
 * @param {string} userId - User ID
 * @returns {Array} User's signature requests
 */
function getSignaturesForUser(userId) {
  const db = getDb();
  return db.data.signatures.filter(s => s.user_id === userId);
}

/**
 * Get pending signature for ECN
 * @param {string} ecn - ECN
 * @returns {Object|null} Pending signature
 */
function getPendingSignatureForEcn(ecn) {
  const db = getDb();
  return db.data.signatures.find(
    s => s.ecn === ecn && s.status === ESIGN_STATUS.PENDING
  ) || null;
}

/**
 * Complete e-signature
 * @param {string} signatureId - Signature ID
 * @param {Object} signatureData - Signature data (base64 image, etc.)
 * @returns {Promise<Object>} Updated signature record
 */
async function completeSignature(signatureId, signatureData) {
  const db = getDb();
  const signature = db.data.signatures.find(
    s => s.signature_id === signatureId
  );
  
  if (!signature) {
    throw new Error('Signature request not found');
  }
  
  if (signature.status !== ESIGN_STATUS.PENDING) {
    throw new Error('Signature request is not pending');
  }
  
  signature.status = ESIGN_STATUS.COMPLETED;
  signature.signed_at = new Date().toISOString();
  signature.signature_data = signatureData;
  
  await saveDb();
  
  return signature;
}

/**
 * Cancel signature request
 * @param {string} signatureId - Signature ID
 * @returns {Promise<Object>} Updated signature record
 */
async function cancelSignature(signatureId) {
  const db = getDb();
  const signature = db.data.signatures.find(
    s => s.signature_id === signatureId
  );
  
  if (!signature) {
    throw new Error('Signature request not found');
  }
  
  signature.status = ESIGN_STATUS.CANCELLED;
  signature.updated_at = new Date().toISOString();
  
  await saveDb();
  
  return signature;
}

module.exports = {
  createSignatureRequest,
  getSignatureById,
  getSignaturesForUser,
  getPendingSignatureForEcn,
  completeSignature,
  cancelSignature
};
```

### Task 6.7: Services Index

```javascript
// src/services/index.js
module.exports = {
  identityService: require('./identityService'),
  prefillService: require('./prefillService'),
  taskService: require('./taskService'),
  fileService: require('./fileService'),
  batchRegistrationService: require('./batchRegistrationService'),
  esignService: require('./esignService')
};
```

---

## Part 7: Public API Routes

### Task 7.1: Auth Routes (Login/Logout)

```javascript
// src/routes/auth.js
const express = require('express');
const router = express.Router();
const { authenticate, logout } = require('../services/identityService');
const { sendSuccess, sendError } = require('../utils/responseUtils');
const { requireAuth } = require('../middleware/auth');

/**
 * POST /api/login
 * Authenticate user and return token
 */
router.post('/login', async (req, res) => {
  try {
    const { email, password } = req.body;
    
    if (!email || !password) {
      return sendError(res, 'Email and password are required', 400);
    }
    
    const result = await authenticate(email, password);
    
    // Store token in session as well
    req.session.token = result.token;
    req.session.userId = result.user.user_id;
    
    sendSuccess(res, {
      message: 'Login successful',
      token: result.token,
      user: result.user
    });
  } catch (error) {
    sendError(res, error.message, 401);
  }
});

/**
 * POST /api/logout
 * Invalidate user session
 */
router.post('/logout', requireAuth, async (req, res) => {
  try {
    await logout(req.token);
    
    // Clear session
    req.session.destroy();
    
    sendSuccess(res, { message: 'Logout successful' });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * GET /api/me
 * Get current user info
 */
router.get('/me', requireAuth, (req, res) => {
  sendSuccess(res, { user: req.user });
});

module.exports = router;
```

### Task 7.2: Task Manager Routes

```javascript
// src/routes/taskManager.js
const express = require('express');
const router = express.Router();
const { requireAuth } = require('../middleware/auth');
const { validateFormData } = require('../middleware/validateRequest');
const { sendSuccess, sendError } = require('../utils/responseUtils');
const taskService = require('../services/taskService');
const prefillService = require('../services/prefillService');

/**
 * GET /api/tasks
 * Get all tasks for current user
 */
router.get('/', requireAuth, (req, res) => {
  try {
    const tasks = taskService.getTasksForUser(req.user.user_id);
    sendSuccess(res, { tasks });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * GET /api/tasks/current
 * Get current active task
 */
router.get('/current', requireAuth, (req, res) => {
  try {
    const task = taskService.getCurrentTask(req.user.user_id);
    
    if (!task) {
      return sendSuccess(res, { task: null, message: 'All tasks completed' });
    }
    
    // Get prefill data for the task's object type
    const prefillData = prefillService.getPrefillByObjectType(
      req.user.ecn,
      task.object_type
    );
    
    sendSuccess(res, { task, prefillData });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * GET /api/tasks/:taskId
 * Get specific task
 */
router.get('/:taskId', requireAuth, (req, res) => {
  try {
    const task = taskService.getTaskById(req.params.taskId);
    
    if (!task) {
      return sendError(res, 'Task not found', 404);
    }
    
    // Verify user owns this task
    if (task.user_id !== req.user.user_id) {
      return sendError(res, 'Access denied', 403);
    }
    
    sendSuccess(res, { task });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * POST /api/tasks/:taskId/submit
 * Submit form data for a task
 */
router.post('/:taskId/submit', requireAuth, validateFormData, async (req, res) => {
  try {
    const task = taskService.getTaskById(req.params.taskId);
    
    if (!task) {
      return sendError(res, 'Task not found', 404);
    }
    
    if (task.user_id !== req.user.user_id) {
      return sendError(res, 'Access denied', 403);
    }
    
    const { form_data } = req.body;
    const updatedTask = await taskService.submitFormData(
      req.params.taskId,
      form_data
    );
    
    sendSuccess(res, { 
      message: 'Form data submitted',
      task: updatedTask 
    });
  } catch (error) {
    sendError(res, error.message, 400);
  }
});

/**
 * POST /api/tasks/:taskId/complete
 * Complete a task
 */
router.post('/:taskId/complete', requireAuth, async (req, res) => {
  try {
    const task = taskService.getTaskById(req.params.taskId);
    
    if (!task) {
      return sendError(res, 'Task not found', 404);
    }
    
    if (task.user_id !== req.user.user_id) {
      return sendError(res, 'Access denied', 403);
    }
    
    const { add_more_bo } = req.body;
    const result = await taskService.completeTask(
      req.params.taskId,
      add_more_bo
    );
    
    sendSuccess(res, {
      message: 'Task completed',
      ...result
    });
  } catch (error) {
    sendError(res, error.message, 400);
  }
});

/**
 * GET /api/tasks/prefill/:objectType
 * Get prefill data for specific object type
 */
router.get('/prefill/:objectType', requireAuth, (req, res) => {
  try {
    const prefillData = prefillService.getPrefillByObjectType(
      req.user.ecn,
      req.params.objectType
    );
    
    sendSuccess(res, { prefillData });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

module.exports = router;
```

### Task 7.3: Upload Routes

```javascript
// src/routes/upload.js
const express = require('express');
const router = express.Router();
const multer = require('multer');
const { requireAuth } = require('../middleware/auth');
const { sendSuccess, sendError } = require('../utils/responseUtils');
const fileService = require('../services/fileService');
const taskService = require('../services/taskService');
const { MAX_FILE_SIZE } = require('../config/constants');

// Configure multer for memory storage
const upload = multer({
  storage: multer.memoryStorage(),
  limits: {
    fileSize: MAX_FILE_SIZE
  },
  fileFilter: (req, file, cb) => {
    const allowedTypes = ['application/pdf', 'image/png', 'image/jpeg'];
    if (allowedTypes.includes(file.mimetype)) {
      cb(null, true);
    } else {
      cb(new Error('Invalid file type. Only PDF, PNG, and JPG are allowed.'));
    }
  }
});

/**
 * POST /api/upload
 * Upload a file
 */
router.post('/', requireAuth, upload.single('file'), async (req, res) => {
  try {
    if (!req.file) {
      return sendError(res, 'No file provided', 400);
    }
    
    const { task_id } = req.body;
    
    // Validate task if provided
    if (task_id) {
      const task = taskService.getTaskById(task_id);
      if (!task || task.user_id !== req.user.user_id) {
        return sendError(res, 'Invalid task', 400);
      }
    }
    
    const fileRecord = await fileService.saveFile(
      req.file,
      req.user.user_id,
      task_id
    );
    
    // If task_id provided, add document to task
    if (task_id) {
      await taskService.addDocumentToTask(task_id, {
        document_id: fileRecord.file_id,
        original_name: fileRecord.original_name,
        mime_type: fileRecord.mime_type
      });
    }
    
    sendSuccess(res, {
      message: 'File uploaded successfully',
      file: {
        file_id: fileRecord.file_id,
        original_name: fileRecord.original_name,
        mime_type: fileRecord.mime_type,
        size: fileRecord.size
      }
    }, 201);
  } catch (error) {
    sendError(res, error.message, 400);
  }
});

/**
 * GET /api/upload/:fileId
 * Download a file
 */
router.get('/:fileId', requireAuth, async (req, res) => {
  try {
    const file = fileService.getFileById(req.params.fileId);
    
    if (!file) {
      return sendError(res, 'File not found', 404);
    }
    
    if (file.user_id !== req.user.user_id) {
      return sendError(res, 'Access denied', 403);
    }
    
    const fileData = await fileService.getFileBuffer(req.params.fileId);
    
    res.set({
      'Content-Type': fileData.mime_type,
      'Content-Disposition': `attachment; filename="${fileData.original_name}"`,
      'Content-Length': fileData.buffer.length
    });
    
    res.send(fileData.buffer);
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * DELETE /api/upload/:fileId
 * Delete a file
 */
router.delete('/:fileId', requireAuth, async (req, res) => {
  try {
    const file = fileService.getFileById(req.params.fileId);
    
    if (!file) {
      return sendError(res, 'File not found', 404);
    }
    
    // Remove from task if associated
    if (file.task_id) {
      await taskService.removeDocumentFromTask(file.task_id, file.file_id);
    }
    
    await fileService.deleteFileById(req.params.fileId, req.user.user_id);
    
    sendSuccess(res, { message: 'File deleted successfully' });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * GET /api/upload/task/:taskId
 * Get all files for a task
 */
router.get('/task/:taskId', requireAuth, (req, res) => {
  try {
    const task = taskService.getTaskById(req.params.taskId);
    
    if (!task || task.user_id !== req.user.user_id) {
      return sendError(res, 'Task not found', 404);
    }
    
    const files = fileService.getFilesForTask(req.params.taskId);
    
    sendSuccess(res, { files });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

module.exports = router;
```

### Task 7.4: E-Sign Routes

```javascript
// src/routes/esign.js
const express = require('express');
const router = express.Router();
const { requireAuth } = require('../middleware/auth');
const { sendSuccess, sendError } = require('../utils/responseUtils');
const esignService = require('../services/esignService');

/**
 * GET /api/esign
 * Get signature requests for current user
 */
router.get('/', requireAuth, (req, res) => {
  try {
    const signatures = esignService.getSignaturesForUser(req.user.user_id);
    sendSuccess(res, { signatures });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * GET /api/esign/pending
 * Get pending signature for current user's ECN
 */
router.get('/pending', requireAuth, (req, res) => {
  try {
    const signature = esignService.getPendingSignatureForEcn(req.user.ecn);
    sendSuccess(res, { signature });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * POST /api/esign
 * Create new signature request
 */
router.post('/', requireAuth, async (req, res) => {
  try {
    const { document_ids, signer_name, signer_title } = req.body;
    
    if (!signer_name) {
      return sendError(res, 'Signer name is required', 400);
    }
    
    const signature = await esignService.createSignatureRequest(
      req.user.user_id,
      req.user.ecn,
      { document_ids, signer_name, signer_title }
    );
    
    sendSuccess(res, { signature }, 201);
  } catch (error) {
    sendError(res, error.message, 400);
  }
});

/**
 * GET /api/esign/:signatureId
 * Get specific signature request
 */
router.get('/:signatureId', requireAuth, (req, res) => {
  try {
    const signature = esignService.getSignatureById(req.params.signatureId);
    
    if (!signature) {
      return sendError(res, 'Signature not found', 404);
    }
    
    if (signature.user_id !== req.user.user_id) {
      return sendError(res, 'Access denied', 403);
    }
    
    sendSuccess(res, { signature });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * POST /api/esign/:signatureId/sign
 * Complete signature
 */
router.post('/:signatureId/sign', requireAuth, async (req, res) => {
  try {
    const signature = esignService.getSignatureById(req.params.signatureId);
    
    if (!signature) {
      return sendError(res, 'Signature not found', 404);
    }
    
    if (signature.user_id !== req.user.user_id) {
      return sendError(res, 'Access denied', 403);
    }
    
    const { signature_image, ip_address } = req.body;
    
    if (!signature_image) {
      return sendError(res, 'Signature image is required', 400);
    }
    
    const completed = await esignService.completeSignature(
      req.params.signatureId,
      {
        signature_image,
        ip_address: ip_address || req.ip,
        signed_at: new Date().toISOString()
      }
    );
    
    sendSuccess(res, { 
      message: 'Signature completed',
      signature: completed 
    });
  } catch (error) {
    sendError(res, error.message, 400);
  }
});

/**
 * POST /api/esign/:signatureId/cancel
 * Cancel signature request
 */
router.post('/:signatureId/cancel', requireAuth, async (req, res) => {
  try {
    const signature = esignService.getSignatureById(req.params.signatureId);
    
    if (!signature) {
      return sendError(res, 'Signature not found', 404);
    }
    
    if (signature.user_id !== req.user.user_id) {
      return sendError(res, 'Access denied', 403);
    }
    
    const cancelled = await esignService.cancelSignature(req.params.signatureId);
    
    sendSuccess(res, { 
      message: 'Signature cancelled',
      signature: cancelled 
    });
  } catch (error) {
    sendError(res, error.message, 400);
  }
});

module.exports = router;
```

### Task 7.5: Logger Routes

```javascript
// src/routes/logger.js
const express = require('express');
const router = express.Router();
const { getDb, saveDb } = require('../config/database');
const { sendSuccess, sendError } = require('../utils/responseUtils');
const { optionalAuth } = require('../middleware/auth');

/**
 * POST /api/logger
 * Log client-side event
 */
router.post('/', optionalAuth, async (req, res) => {
  try {
    const { level, message, context, stack } = req.body;
    
    if (!level || !message) {
      return sendError(res, 'Level and message are required', 400);
    }
    
    const validLevels = ['debug', 'info', 'warn', 'error'];
    if (!validLevels.includes(level)) {
      return sendError(res, `Invalid level. Must be one of: ${validLevels.join(', ')}`, 400);
    }
    
    const db = getDb();
    
    const logEntry = {
      timestamp: new Date().toISOString(),
      source: 'client',
      level,
      message,
      context: context || {},
      stack: stack || null,
      user_id: req.user?.user_id || null,
      user_agent: req.headers['user-agent'],
      ip: req.ip
    };
    
    db.data.clientLogs.push(logEntry);
    
    // Keep only last 500 client logs
    if (db.data.clientLogs.length > 500) {
      db.data.clientLogs = db.data.clientLogs.slice(-500);
    }
    
    await saveDb();
    
    sendSuccess(res, { message: 'Log recorded' }, 201);
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

/**
 * GET /api/logger
 * Get recent logs (admin only - simplified for demo)
 */
router.get('/', async (req, res) => {
  try {
    const db = getDb();
    const { limit = 50, level, source } = req.query;
    
    let logs = [...db.data.logs, ...db.data.clientLogs];
    
    // Sort by timestamp descending
    logs.sort((a, b) => new Date(b.timestamp) - new Date(a.timestamp));
    
    // Filter by level if specified
    if (level) {
      logs = logs.filter(l => l.level === level);
    }
    
    // Filter by source if specified
    if (source) {
      logs = logs.filter(l => l.source === source);
    }
    
    // Limit results
    logs = logs.slice(0, parseInt(limit));
    
    sendSuccess(res, { logs });
  } catch (error) {
    sendError(res, error.message, 500);
  }
});

module.exports = router;
```

### Task 7.6: Pages Routes (EJS Views)

```javascript
// src/routes/pages.js
const express = require('express');
const router = express.Router();
const { optionalAuth, requireAuth } = require('../middleware/auth');
const taskService = require('../services/taskService');
const { getUserById } = require('../services/identityService');

/**
 * GET /
 * Redirect to login or dashboard
 */
router.get('/', optionalAuth, (req, res) => {
  if (req.user) {
    return res.redirect('/dashboard');
  }
  res.redirect('/login');
});

/**
 * GET /login
 * Login page
 */
router.get('/login', optionalAuth, (req, res) => {
  if (req.user) {
    return res.redirect('/dashboard');
  }
  
  res.render('login', {
    title: 'Login',
    error: req.query.error || null
  });
});

/**
 * GET /dashboard
 * Dashboard page - loads React app
 */
router.get('/dashboard', requireAuth, async (req, res) => {
  try {
    const tasks = taskService.getTasksForUser(req.user.user_id);
    const currentTask = taskService.getCurrentTask(req.user.user_id);
    
    res.render('dashboard', {
      title: 'Dashboard',
      user: req.user,
      tasks,
      currentTask,
      apiBaseUrl: process.env.API_BASE_URL || '/api'
    });
  } catch (error) {
    res.render('error', {
      title: 'Error',
      message: error.message
    });
  }
});

/**
 * GET /esign/:signatureId
 * E-Signature page
 */
router.get('/esign/:signatureId', requireAuth, async (req, res) => {
  try {
    const esignService = require('../services/esignService');
    const signature = esignService.getSignatureById(req.params.signatureId);
    
    if (!signature || signature.user_id !== req.user.user_id) {
      return res.render('error', {
        title: 'Not Found',
        message: 'Signature request not found'
      });
    }
    
    res.render('esign', {
      title: 'E-Signature',
      user: req.user,
      signature
    });
  } catch (error) {
    res.render('error', {
      title: 'Error',
      message: error.message
    });
  }
});

/**
 * POST /login
 * Handle login form submission
 */
router.post('/login', async (req, res) => {
  try {
    const { authenticate } = require('../services/identityService');
    const { email, password } = req.body;
    
    const result = await authenticate(email, password);
    
    req.session.token = result.token;
    req.session.userId = result.user.user_id;
    
    res.redirect('/dashboard');
  } catch (error) {
    res.redirect(`/login?error=${encodeURIComponent(error.message)}`);
  }
});

/**
 * GET /logout
 * Logout and redirect to login
 */
router.get('/logout', (req, res) => {
  req.session.destroy();
  res.redirect('/login');
});

module.exports = router;
```

### Task 7.7: Routes Index

```javascript
// src/routes/index.js
const express = require('express');

function setupRoutes(app) {
  // Page routes (EJS views)
  app.use('/', require('./pages'));
  
  // API routes
  app.use('/api', require('./auth'));
  app.use('/api/tasks', require('./taskManager'));
  app.use('/api/upload', require('./upload'));
  app.use('/api/esign', require('./esign'));
  app.use('/api/logger', require('./logger'));
}

module.exports = { setupRoutes };
```

---

## Part 8: EJS Views

### Task 8.1: Layout Template

```ejs
<!-- src/views/partials/header.ejs -->
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title><%= title %> - Entity Verification</title>
  <link rel="stylesheet" href="/css/styles.css">
</head>
<body>
  <header class="app-header">
    <div class="container">
      <h1 class="logo">Entity Verification</h1>
      <% if (typeof user !== 'undefined' && user) { %>
        <nav class="user-nav">
          <span class="user-email"><%= user.email %></span>
          <a href="/logout" class="btn btn-link">Logout</a>
        </nav>
      <% } %>
    </div>
  </header>
  <main class="app-main">
    <div class="container">
```

```ejs
<!-- src/views/partials/footer.ejs -->
    </div>
  </main>
  <footer class="app-footer">
    <div class="container">
      <p>&copy; <%= new Date().getFullYear() %> Entity Verification System</p>
    </div>
  </footer>
</body>
</html>
```

### Task 8.2: Login Page

```ejs
<!-- src/views/login.ejs -->
<%- include('partials/header', { title, user: null }) %>

<div class="login-container">
  <div class="login-card">
    <h2>Sign In</h2>
    
    <% if (error) { %>
      <div class="alert alert-error">
        <%= error %>
      </div>
    <% } %>
    
    <form action="/login" method="POST" class="login-form">
      <div class="form-group">
        <label for="email">Email Address</label>
        <input 
          type="email" 
          id="email" 
          name="email" 
          required 
          autocomplete="email"
          placeholder="Enter your email"
        >
      </div>
      
      <div class="form-group">
        <label for="password">Password</label>
        <input 
          type="password" 
          id="password" 
          name="password" 
          required 
          autocomplete="current-password"
          placeholder="Enter your password"
        >
      </div>
      
      <button type="submit" class="btn btn-primary btn-block">
        Sign In
      </button>
    </form>
  </div>
</div>

<%- include('partials/footer') %>
```

### Task 8.3: Dashboard Page

```ejs
<!-- src/views/dashboard.ejs -->
<%- include('partials/header', { title, user }) %>

<div class="dashboard-container">
  <div class="dashboard-header">
    <h2>Welcome, <%= user.email %></h2>
    <p>ECN: <%= user.ecn %></p>
  </div>
  
  <div class="task-summary">
    <h3>Task Progress</h3>
    <div class="progress-bar">
      <% 
        const completedCount = tasks.filter(t => t.status === 'completed').length;
        const progress = tasks.length > 0 ? (completedCount / tasks.length * 100) : 0;
      %>
      <div class="progress-fill" style="width: <%= progress %>%"></div>
    </div>
    <p><%= completedCount %> of <%= tasks.length %> tasks completed</p>
  </div>
  
  <% if (currentTask) { %>
    <div class="current-task-card">
      <h3>Current Task</h3>
      <p class="task-type"><%= currentTask.task_type.replace(/_/g, ' ') %></p>
      <p class="task-status">Status: <%= currentTask.status %></p>
    </div>
  <% } else { %>
    <div class="all-complete-card">
      <h3>All Tasks Completed!</h3>
      <p>You have completed all verification tasks.</p>
    </div>
  <% } %>
  
  <!-- React App Mount Point -->
  <div id="react-app" 
    data-user='<%= JSON.stringify(user) %>'
    data-tasks='<%= JSON.stringify(tasks) %>'
    data-current-task='<%= JSON.stringify(currentTask) %>'
    data-api-base='<%= apiBaseUrl %>'>
  </div>
</div>

<script>
  // Pass data to React app
  window.__INITIAL_STATE__ = {
    user: <%- JSON.stringify(user) %>,
    tasks: <%- JSON.stringify(tasks) %>,
    currentTask: <%- JSON.stringify(currentTask) %>,
    apiBaseUrl: '<%= apiBaseUrl %>'
  };
</script>

<!-- React app bundle would be loaded here -->
<script src="/js/react-app.bundle.js" defer></script>

<%- include('partials/footer') %>
```

### Task 8.4: E-Sign Page

```ejs
<!-- src/views/esign.ejs -->
<%- include('partials/header', { title, user }) %>

<div class="esign-container">
  <h2>Electronic Signature</h2>
  
  <div class="signature-details">
    <p><strong>Signer:</strong> <%= signature.signer_name %></p>
    <% if (signature.signer_title) { %>
      <p><strong>Title:</strong> <%= signature.signer_title %></p>
    <% } %>
    <p><strong>Status:</strong> 
      <span class="status-badge status-<%= signature.status %>">
        <%= signature.status %>
      </span>
    </p>
  </div>
  
  <% if (signature.status === 'pending') { %>
    <div class="signature-form">
      <form id="signature-form" action="/api/esign/<%= signature.signature_id %>/sign" method="POST">
        <div class="form-group">
          <label>Draw Your Signature</label>
          <div class="signature-pad-container">
            <canvas id="signature-pad" width="500" height="200"></canvas>
          </div>
          <input type="hidden" id="signature_image" name="signature_image">
        </div>
        
        <div class="form-actions">
          <button type="button" id="clear-btn" class="btn btn-secondary">
            Clear
          </button>
          <button type="submit" class="btn btn-primary">
            Sign Document
          </button>
        </div>
      </form>
    </div>
    
    <script src="/js/signature-pad.min.js"></script>
    <script>
      document.addEventListener('DOMContentLoaded', function() {
        const canvas = document.getElementById('signature-pad');
        const signaturePad = new SignaturePad(canvas);
        
        document.getElementById('clear-btn').addEventListener('click', function() {
          signaturePad.clear();
        });
        
        document.getElementById('signature-form').addEventListener('submit', async function(e) {
          e.preventDefault();
          
          if (signaturePad.isEmpty()) {
            alert('Please provide a signature');
            return;
          }
          
          const signatureData = signaturePad.toDataURL();
          
          try {
            const response = await fetch('/api/esign/<%= signature.signature_id %>/sign', {
              method: 'POST',
              headers: {
                'Content-Type': 'application/json'
              },
              body: JSON.stringify({
                signature_image: signatureData,
                ip_address: null
              })
            });
            
            const result = await response.json();
            
            if (result.success) {
              alert('Signature completed successfully!');
              window.location.href = '/dashboard';
            } else {
              alert('Error: ' + result.error.message);
            }
          } catch (error) {
            alert('Failed to submit signature');
          }
        });
      });
    </script>
  <% } else if (signature.status === 'completed') { %>
    <div class="signature-complete">
      <p>Document was signed on <%= new Date(signature.signed_at).toLocaleString() %></p>
      <% if (signature.signature_data && signature.signature_data.signature_image) { %>
        <div class="signature-preview">
          <img src="<%= signature.signature_data.signature_image %>" alt="Signature">
        </div>
      <% } %>
    </div>
  <% } %>
  
  <div class="form-actions">
    <a href="/dashboard" class="btn btn-link">Back to Dashboard</a>
  </div>
</div>

<%- include('partials/footer') %>
```

### Task 8.5: Error Page

```ejs
<!-- src/views/error.ejs -->
<%- include('partials/header', { title: 'Error', user: typeof user !== 'undefined' ? user : null }) %>

<div class="error-container">
  <div class="error-card">
    <h2>Error</h2>
    <p class="error-message"><%= message %></p>
    <a href="/" class="btn btn-primary">Go Home</a>
  </div>
</div>

<%- include('partials/footer') %>
```

### Task 8.6: Basic CSS Styles

```css
/* public/css/styles.css */
* {
  box-sizing: border-box;
  margin: 0;
  padding: 0;
}

body {
  font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
  line-height: 1.6;
  color: #333;
  background-color: #f5f5f5;
}

.container {
  max-width: 1200px;
  margin: 0 auto;
  padding: 0 20px;
}

/* Header */
.app-header {
  background-color: #2c3e50;
  color: white;
  padding: 15px 0;
}

.app-header .container {
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.logo {
  font-size: 1.5rem;
}

.user-nav {
  display: flex;
  align-items: center;
  gap: 20px;
}

.user-email {
  opacity: 0.8;
}

/* Main Content */
.app-main {
  min-height: calc(100vh - 130px);
  padding: 40px 0;
}

/* Footer */
.app-footer {
  background-color: #2c3e50;
  color: white;
  padding: 20px 0;
  text-align: center;
}

/* Buttons */
.btn {
  display: inline-block;
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  text-decoration: none;
  font-size: 1rem;
  transition: background-color 0.2s;
}

.btn-primary {
  background-color: #3498db;
  color: white;
}

.btn-primary:hover {
  background-color: #2980b9;
}

.btn-secondary {
  background-color: #95a5a6;
  color: white;
}

.btn-secondary:hover {
  background-color: #7f8c8d;
}

.btn-link {
  background: none;
  color: white;
  text-decoration: underline;
}

.btn-block {
  display: block;
  width: 100%;
}

/* Forms */
.form-group {
  margin-bottom: 20px;
}

.form-group label {
  display: block;
  margin-bottom: 5px;
  font-weight: 500;
}

.form-group input {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 1rem;
}

.form-group input:focus {
  outline: none;
  border-color: #3498db;
}

/* Alerts */
.alert {
  padding: 15px;
  border-radius: 4px;
  margin-bottom: 20px;
}

.alert-error {
  background-color: #fee;
  border: 1px solid #fcc;
  color: #c00;
}

/* Login Page */
.login-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}

.login-card {
  background: white;
  padding: 40px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0,0,0,0.1);
  width: 100%;
  max-width: 400px;
}

.login-card h2 {
  text-align: center;
  margin-bottom: 30px;
}

/* Dashboard */
.dashboard-container {
  max-width: 800px;
  margin: 0 auto;
}

.dashboard-header {
  margin-bottom: 30px;
}

.task-summary {
  background: white;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.progress-bar {
  height: 20px;
  background: #eee;
  border-radius: 10px;
  overflow: hidden;
  margin: 10px 0;
}

.progress-fill {
  height: 100%;
  background: #27ae60;
  transition: width 0.3s;
}

.current-task-card,
.all-complete-card {
  background: white;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.task-type {
  text-transform: capitalize;
  font-size: 1.2rem;
  font-weight: 500;
}

/* Status Badges */
.status-badge {
  display: inline-block;
  padding: 4px 12px;
  border-radius: 12px;
  font-size: 0.85rem;
  font-weight: 500;
}

.status-pending {
  background: #fff3cd;
  color: #856404;
}

.status-in_progress {
  background: #cce5ff;
  color: #004085;
}

.status-completed {
  background: #d4edda;
  color: #155724;
}

/* E-Sign Page */
.esign-container {
  max-width: 600px;
  margin: 0 auto;
}

.signature-details {
  background: white;
  padding: 20px;
  border-radius: 8px;
  margin-bottom: 20px;
}

.signature-pad-container {
  border: 2px solid #ddd;
  border-radius: 4px;
  background: white;
}

.signature-pad-container canvas {
  display: block;
  width: 100%;
}

.signature-preview img {
  max-width: 100%;
  border: 1px solid #ddd;
}

.form-actions {
  margin-top: 20px;
  display: flex;
  gap: 10px;
}

/* Error Page */
.error-container {
  display: flex;
  justify-content: center;
  align-items: center;
  min-height: 60vh;
}

.error-card {
  background: white;
  padding: 40px;
  border-radius: 8px;
  text-align: center;
}

.error-message {
  color: #c00;
  margin: 20px 0;
}
```

---

## Part 9: Main Application Entry

### Task 9.1: Main App Entry Point

```javascript
// src/app.js
const express = require('express');
const session = require('express-session');
const path = require('path');
const { initDb } = require('./config/database');
const { setupRoutes } = require('./routes');
const { errorHandler, notFoundHandler } = require('./middleware/errorHandler');
const { logRequest } = require('./middleware/requestLogger');

const app = express();

// View engine setup
app.set('view engine', 'ejs');
app.set('views', path.join(__dirname, 'views'));

// Static files
app.use(express.static(path.join(__dirname, '../public')));

// Body parsing
app.use(express.json({ limit: '10mb' }));
app.use(express.urlencoded({ extended: true }));

// Session configuration
app.use(session({
  secret: process.env.SESSION_SECRET || 'your-session-secret-change-in-production',
  resave: false,
  saveUninitialized: false,
  cookie: {
    secure: process.env.NODE_ENV === 'production',
    httpOnly: true,
    maxAge: 24 * 60 * 60 * 1000 // 24 hours
  }
}));

// Request logging
app.use(logRequest);

// Setup routes
setupRoutes(app);

// Error handling
app.use(notFoundHandler);
app.use(errorHandler);

/**
 * Start the server
 * @param {number} port - Port number
 */
async function startServer(port = 3000) {
  try {
    // Initialize database
    await initDb();
    console.log('Database initialized');
    
    app.listen(port, () => {
      console.log(`Server running on http://localhost:${port}`);
      console.log(`API available at http://localhost:${port}/api`);
    });
  } catch (error) {
    console.error('Failed to start server:', error);
    process.exit(1);
  }
}

module.exports = { app, startServer };
```

### Task 9.2: Server Entry Point

```javascript
// src/server.js
require('dotenv').config();
const { startServer } = require('./app');

const PORT = process.env.PORT || 3000;

startServer(PORT);
```

### Task 9.3: Environment Configuration

```bash
# .env.example
NODE_ENV=development
PORT=3000
SESSION_SECRET=your-super-secret-session-key-change-this
API_BASE_URL=/api
DB_PATH=./data/db.json
UPLOAD_DIR=./uploads
MAX_FILE_SIZE=5242880
```

---

## Part 10: Seed Data and Testing

### Task 10.1: Database Seed Script

```javascript
// scripts/seed.js
const path = require('path');
const { initDb, getDb, saveDb, generateId } = require('../src/config/database');
const bcrypt = require('bcryptjs');

const seedData = {
  users: [
    {
      user_id: generateId(),
      email: 'control@example.com',
      password: 'password123',
      ecn: 'ECN-001',
      status: 'active'
    }
  ],
  prefillData: [
    {
      ecn: { ecn_value: 'ECN-001', status: 'active' },
      object_type: 'individual_and_legal_entity',
      first_name: 'John',
      last_name: 'Doe',
      entity_name: 'Acme Corporation',
      street_address_1: '123 Main Street',
      city: 'New York',
      state: 'NY',
      zip: '10001',
      country: 'USA',
      tin: '123456789',
      related_parties: [
        {
          object_type: 'beneficial_owner',
          first_name: 'Jane',
          last_name: 'Smith',
          dob: '1985-05-15',
          ownership_percentage: '25'
        }
      ]
    }
  ]
};

async function seed() {
  try {
    await initDb();
    const db = getDb();
    
    console.log('Seeding users...');
    for (const userData of seedData.users) {
      const existing = db.data.users.find(u => u.email === userData.email);
      if (!existing) {
        const passwordHash = await bcrypt.hash(userData.password, 10);
        db.data.users.push({
          ...userData,
          password_hash: passwordHash,
          created_at: new Date().toISOString()
        });
        console.log(`  Created user: ${userData.email}`);
        
        // Create tasks for user
        const { createInitialTasks } = require('../src/services/taskService');
        await createInitialTasks(userData.user_id, userData.ecn);
        console.log(`  Created tasks for ECN: ${userData.ecn}`);
      } else {
        console.log(`  User already exists: ${userData.email}`);
      }
    }
    
    console.log('Seeding prefill data...');
    for (const prefill of seedData.prefillData) {
      const existing = db.data.prefillData.find(
        p => p.ecn?.ecn_value === prefill.ecn.ecn_value
      );
      if (!existing) {
        db.data.prefillData.push(prefill);
        console.log(`  Created prefill for ECN: ${prefill.ecn.ecn_value}`);
      } else {
        console.log(`  Prefill already exists for ECN: ${prefill.ecn.ecn_value}`);
      }
    }
    
    await saveDb();
    console.log('Seed completed successfully!');
    
    // Print login credentials
    console.log('\n--- Test Credentials ---');
    seedData.users.forEach(u => {
      console.log(`Email: ${u.email}`);
      console.log(`Password: ${u.password}`);
      console.log(`ECN: ${u.ecn}`);
      console.log('');
    });
    
  } catch (error) {
    console.error('Seed failed:', error);
    process.exit(1);
  }
}

seed();
```

### Task 10.2: Sample Registration JSON

```json
// data/registrations/sample-registration.json
[
  {
    "email": "user1@example.com",
    "password": "securepass123",
    "ecn": "ECN-002",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Alice",
      "last_name": "Johnson",
      "entity_name": "Johnson Enterprises LLC",
      "street_address_1": "456 Oak Avenue",
      "city": "Chicago",
      "state": "IL",
      "zip": "60601",
      "country": "USA",
      "tin": "987654321"
    }
  },
  {
    "email": "user2@example.com",
    "password": "anotherpass456",
    "ecn": "ECN-003",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Bob",
      "last_name": "Williams",
      "entity_name": "Williams Trust",
      "trust_name": "Williams Family Trust",
      "street_address_1": "789 Pine Road",
      "city": "Los Angeles",
      "state": "CA",
      "zip": "90001",
      "country": "USA"
    }
  }
]
```

### Task 10.3: Test Suite

```javascript
// tests/api.test.js
const request = require('supertest');
const { app } = require('../src/app');
const { initDb, getDb, resetDb } = require('../src/config/database');

describe('API Server Tests', () => {
  let authToken;
  
  beforeAll(async () => {
    await initDb();
  });
  
  beforeEach(async () => {
    await resetDb();
  });
  
  describe('Auth Routes', () => {
    test('POST /api/login - should fail with invalid credentials', async () => {
      const response = await request(app)
        .post('/api/login')
        .send({ email: 'invalid@example.com', password: 'wrong' });
      
      expect(response.status).toBe(401);
      expect(response.body.success).toBe(false);
    });
    
    test('POST /api/login - should require email and password', async () => {
      const response = await request(app)
        .post('/api/login')
        .send({});
      
      expect(response.status).toBe(400);
    });
  });
  
  describe('Task Routes', () => {
    test('GET /api/tasks - should require authentication', async () => {
      const response = await request(app).get('/api/tasks');
      expect(response.status).toBe(401);
    });
  });
  
  describe('Upload Routes', () => {
    test('POST /api/upload - should require authentication', async () => {
      const response = await request(app).post('/api/upload');
      expect(response.status).toBe(401);
    });
  });
  
  describe('Logger Routes', () => {
    test('POST /api/logger - should log client events', async () => {
      const response = await request(app)
        .post('/api/logger')
        .send({
          level: 'info',
          message: 'Test log message',
          context: { page: 'test' }
        });
      
      expect(response.status).toBe(201);
      expect(response.body.success).toBe(true);
    });
    
    test('POST /api/logger - should validate log level', async () => {
      const response = await request(app)
        .post('/api/logger')
        .send({
          level: 'invalid',
          message: 'Test'
        });
      
      expect(response.status).toBe(400);
    });
  });
});
```

### Task 10.4: Package.json Scripts

Update package.json with all required scripts:

```json
{
  "scripts": {
    "start": "node src/server.js",
    "dev": "nodemon src/server.js",
    "seed": "node scripts/seed.js",
    "test": "jest --coverage",
    "test:watch": "jest --watch",
    "lint": "eslint src/ tests/",
    "lint:fix": "eslint src/ tests/ --fix"
  }
}
```

---

## Part 11: Integration with React UI

### Task 11.1: CORS Configuration for Development

```javascript
// src/middleware/cors.js
const cors = require('cors');

const corsOptions = {
  origin: process.env.NODE_ENV === 'production' 
    ? process.env.FRONTEND_URL 
    : ['http://localhost:8080', 'http://localhost:3001'],
  credentials: true,
  methods: ['GET', 'POST', 'PUT', 'DELETE', 'OPTIONS'],
  allowedHeaders: ['Content-Type', 'Authorization']
};

module.exports = cors(corsOptions);
```

### Task 11.2: API Client Helper for React

Provide this helper for the React UI project to use:

```javascript
// Integration guide for React UI
// The React app should use this pattern to communicate with the API

/**
 * API configuration for React UI project
 * Place in src/services/api.js in the UI project
 */
const API_BASE = process.env.REACT_APP_API_URL || '/api';

const api = {
  async request(endpoint, options = {}) {
    const token = localStorage.getItem('authToken');
    
    const config = {
      headers: {
        'Content-Type': 'application/json',
        ...(token && { 'Authorization': `Bearer ${token}` }),
        ...options.headers
      },
      ...options
    };
    
    const response = await fetch(`${API_BASE}${endpoint}`, config);
    const data = await response.json();
    
    if (!response.ok) {
      throw new Error(data.error?.message || 'Request failed');
    }
    
    return data;
  },
  
  login: (email, password) => 
    api.request('/login', {
      method: 'POST',
      body: JSON.stringify({ email, password })
    }),
  
  logout: () => 
    api.request('/logout', { method: 'POST' }),
  
  getTasks: () => 
    api.request('/tasks'),
  
  getCurrentTask: () => 
    api.request('/tasks/current'),
  
  submitForm: (taskId, formData) =>
    api.request(`/tasks/${taskId}/submit`, {
      method: 'POST',
      body: JSON.stringify({ form_data: formData })
    }),
  
  completeTask: (taskId, addMoreBo = false) =>
    api.request(`/tasks/${taskId}/complete`, {
      method: 'POST',
      body: JSON.stringify({ add_more_bo: addMoreBo })
    }),
  
  uploadFile: async (file, taskId) => {
    const formData = new FormData();
    formData.append('file', file);
    if (taskId) formData.append('task_id', taskId);
    
    const token = localStorage.getItem('authToken');
    const response = await fetch(`${API_BASE}/upload`, {
      method: 'POST',
      headers: token ? { 'Authorization': `Bearer ${token}` } : {},
      body: formData
    });
    
    return response.json();
  },
  
  getPrefill: (objectType) =>
    api.request(`/tasks/prefill/${objectType}`)
};

export default api;
```

---

## Summary

This API server project provides:

1. **Authentication**: Token-based login/logout with session management
2. **Task Management**: Full workflow with sequential task unlocking and BO loops
3. **File Upload**: PDF/PNG/JPG support with validation
4. **E-Signature**: Digital signature capture and storage
5. **Prefill Data**: ECN-based data retrieval for form pre-population
6. **Batch Registration**: JSON-based user bulk registration
7. **Logging**: Client and server-side request logging
8. **EJS Views**: Login, Dashboard, and E-Sign pages

**To Run:**
```bash
npm install
npm run seed    # Create test user
npm run dev     # Start development server
```

**Test Credentials:**
- Email: control@example.com
- Password: password123
- ECN: ECN-001

---

## Part 12: Health Check, API Documentation & Service Registration

### Task 12.1: Health Check Route

```javascript
// src/routes/health.js
const express = require('express');
const router = express.Router();
const os = require('os');
const { getDb } = require('../config/database');
const config = require('../config');

const startTime = Date.now();
let requestCount = 0;
let errorCount = 0;

/**
 * Increment request counter (call from middleware)
 */
function incrementRequestCount() {
  requestCount++;
}

/**
 * Increment error counter
 */
function incrementErrorCount() {
  errorCount++;
}

/**
 * Format uptime in human-readable format
 * @param {number} ms - Milliseconds
 * @returns {string} Formatted uptime
 */
function formatUptime(ms) {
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
 * GET /health
 * Basic health check
 */
router.get('/', (req, res) => {
  res.status(200).json({
    status: 'UP',
    service: 'entity-verification-api',
    version: '1.0.0',
    timestamp: new Date().toISOString()
  });
});

/**
 * GET /health/live
 * Kubernetes liveness probe
 */
router.get('/live', (req, res) => {
  res.status(200).json({ status: 'LIVE' });
});

/**
 * GET /health/ready
 * Kubernetes readiness probe - checks database connection
 */
router.get('/ready', async (req, res) => {
  try {
    const db = getDb();
    if (!db || !db.data) {
      return res.status(503).json({ 
        status: 'NOT_READY', 
        reason: 'Database not initialized' 
      });
    }
    res.status(200).json({ status: 'READY' });
  } catch (error) {
    res.status(503).json({ 
      status: 'NOT_READY', 
      reason: error.message 
    });
  }
});

/**
 * GET /health/detailed
 * Detailed health check with metrics
 */
router.get('/detailed', (req, res) => {
  const uptime = Date.now() - startTime;
  const memoryUsage = process.memoryUsage();
  const cpuUsage = os.loadavg();

  let dbStatus = 'UNKNOWN';
  let dbStats = {};
  
  try {
    const db = getDb();
    if (db && db.data) {
      dbStatus = 'CONNECTED';
      dbStats = {
        users: db.data.users?.length || 0,
        tasks: db.data.tasks?.length || 0,
        files: db.data.files?.length || 0,
        sessions: db.data.sessions?.length || 0
      };
    }
  } catch (error) {
    dbStatus = 'ERROR';
  }

  res.status(200).json({
    status: 'UP',
    service: {
      name: 'entity-verification-api',
      version: '1.0.0',
      environment: config.env
    },
    uptime: {
      ms: uptime,
      formatted: formatUptime(uptime)
    },
    metrics: {
      requestCount,
      errorCount,
      errorRate: requestCount > 0 
        ? ((errorCount / requestCount) * 100).toFixed(2) + '%' 
        : '0%'
    },
    memory: {
      heapUsed: Math.round(memoryUsage.heapUsed / 1024 / 1024) + 'MB',
      heapTotal: Math.round(memoryUsage.heapTotal / 1024 / 1024) + 'MB',
      rss: Math.round(memoryUsage.rss / 1024 / 1024) + 'MB',
      external: Math.round(memoryUsage.external / 1024 / 1024) + 'MB'
    },
    cpu: {
      loadAverage1m: cpuUsage[0]?.toFixed(2),
      loadAverage5m: cpuUsage[1]?.toFixed(2),
      loadAverage15m: cpuUsage[2]?.toFixed(2)
    },
    database: {
      status: dbStatus,
      stats: dbStats
    },
    system: {
      platform: os.platform(),
      arch: os.arch(),
      nodeVersion: process.version,
      hostname: os.hostname()
    },
    timestamp: new Date().toISOString()
  });
});

module.exports = router;
module.exports.incrementRequestCount = incrementRequestCount;
module.exports.incrementErrorCount = incrementErrorCount;
```

### Task 12.2: API Documentation Route

```javascript
// src/routes/apiDocs.js
const express = require('express');
const router = express.Router();
const config = require('../config');

/**
 * API endpoint registry
 */
const apiEndpoints = [
  // Auth endpoints
  {
    method: 'POST',
    path: '/api/login',
    description: 'Authenticate user and get token',
    requiresAuth: false,
    requestBody: { email: 'string', password: 'string' },
    response: { token: 'string', user: 'object' }
  },
  {
    method: 'POST',
    path: '/api/logout',
    description: 'Invalidate user session',
    requiresAuth: true,
    response: { message: 'string' }
  },
  {
    method: 'GET',
    path: '/api/me',
    description: 'Get current user info',
    requiresAuth: true,
    response: { user: 'object' }
  },
  // Task endpoints
  {
    method: 'GET',
    path: '/api/tasks',
    description: 'Get all tasks for current user',
    requiresAuth: true,
    response: { tasks: 'array' }
  },
  {
    method: 'GET',
    path: '/api/tasks/current',
    description: 'Get current active task with prefill data',
    requiresAuth: true,
    response: { task: 'object', prefillData: 'object' }
  },
  {
    method: 'GET',
    path: '/api/tasks/:taskId',
    description: 'Get specific task by ID',
    requiresAuth: true,
    response: { task: 'object' }
  },
  {
    method: 'POST',
    path: '/api/tasks/:taskId/submit',
    description: 'Submit form data for a task',
    requiresAuth: true,
    requestBody: { form_data: 'object' },
    response: { task: 'object' }
  },
  {
    method: 'POST',
    path: '/api/tasks/:taskId/complete',
    description: 'Complete a task and unlock next',
    requiresAuth: true,
    requestBody: { add_more_bo: 'boolean' },
    response: { completedTask: 'object', nextTask: 'object' }
  },
  {
    method: 'GET',
    path: '/api/tasks/prefill/:objectType',
    description: 'Get prefill data for object type',
    requiresAuth: true,
    response: { prefillData: 'object' }
  },
  // Upload endpoints
  {
    method: 'POST',
    path: '/api/upload',
    description: 'Upload a file (PDF/PNG/JPG)',
    requiresAuth: true,
    requestBody: { file: 'multipart', task_id: 'string (optional)' },
    response: { file: 'object' }
  },
  {
    method: 'GET',
    path: '/api/upload/:fileId',
    description: 'Download a file',
    requiresAuth: true,
    response: 'file binary'
  },
  {
    method: 'DELETE',
    path: '/api/upload/:fileId',
    description: 'Delete a file',
    requiresAuth: true,
    response: { message: 'string' }
  },
  {
    method: 'GET',
    path: '/api/upload/task/:taskId',
    description: 'Get all files for a task',
    requiresAuth: true,
    response: { files: 'array' }
  },
  // E-Sign endpoints
  {
    method: 'GET',
    path: '/api/esign',
    description: 'Get signature requests for user',
    requiresAuth: true,
    response: { signatures: 'array' }
  },
  {
    method: 'GET',
    path: '/api/esign/pending',
    description: 'Get pending signature for ECN',
    requiresAuth: true,
    response: { signature: 'object' }
  },
  {
    method: 'POST',
    path: '/api/esign',
    description: 'Create signature request',
    requiresAuth: true,
    requestBody: { document_ids: 'array', signer_name: 'string' },
    response: { signature: 'object' }
  },
  {
    method: 'POST',
    path: '/api/esign/:signatureId/sign',
    description: 'Complete e-signature',
    requiresAuth: true,
    requestBody: { signature_image: 'string (base64)' },
    response: { signature: 'object' }
  },
  // Logger endpoints
  {
    method: 'POST',
    path: '/api/logger',
    description: 'Log client-side event',
    requiresAuth: false,
    requestBody: { level: 'string', message: 'string', context: 'object' },
    response: { message: 'string' }
  },
  {
    method: 'GET',
    path: '/api/logger',
    description: 'Get recent logs',
    requiresAuth: false,
    queryParams: { limit: 'number', level: 'string', source: 'string' },
    response: { logs: 'array' }
  },
  // Health endpoints
  {
    method: 'GET',
    path: '/health',
    description: 'Basic health check',
    requiresAuth: false,
    response: { status: 'string' }
  },
  {
    method: 'GET',
    path: '/health/detailed',
    description: 'Detailed health with metrics',
    requiresAuth: false,
    response: 'detailed health object'
  }
];

/**
 * GET /api-docs
 * Get API documentation
 */
router.get('/', (req, res) => {
  const baseUrl = `${req.protocol}://${req.get('host')}`;
  
  res.status(200).json({
    service: 'entity-verification-api',
    version: '1.0.0',
    baseUrl,
    totalEndpoints: apiEndpoints.length,
    endpoints: apiEndpoints
  });
});

/**
 * GET /api-docs/openapi
 * Get OpenAPI 3.0 specification
 */
router.get('/openapi', (req, res) => {
  const baseUrl = `${req.protocol}://${req.get('host')}`;
  
  const paths = {};
  
  apiEndpoints.forEach(endpoint => {
    const pathKey = endpoint.path.replace(/:(\w+)/g, '{$1}');
    if (!paths[pathKey]) {
      paths[pathKey] = {};
    }
    
    const operation = {
      summary: endpoint.description,
      tags: [getTagFromPath(endpoint.path)],
      security: endpoint.requiresAuth ? [{ bearerAuth: [] }] : [],
      responses: {
        '200': { description: 'Successful response' }
      }
    };
    
    if (endpoint.requestBody) {
      operation.requestBody = {
        content: {
          'application/json': {
            schema: { type: 'object' }
          }
        }
      };
    }
    
    paths[pathKey][endpoint.method.toLowerCase()] = operation;
  });
  
  res.status(200).json({
    openapi: '3.0.0',
    info: {
      title: 'Entity Verification API',
      version: '1.0.0',
      description: 'API for entity verification workflow management'
    },
    servers: [{ url: baseUrl }],
    paths,
    components: {
      securitySchemes: {
        bearerAuth: {
          type: 'http',
          scheme: 'bearer'
        }
      }
    }
  });
});

/**
 * Extract tag from path
 */
function getTagFromPath(path) {
  if (path.includes('/tasks')) return 'Tasks';
  if (path.includes('/upload')) return 'Files';
  if (path.includes('/esign')) return 'E-Signature';
  if (path.includes('/logger')) return 'Logging';
  if (path.includes('/health')) return 'Health';
  if (path.includes('/login') || path.includes('/logout') || path.includes('/me')) {
    return 'Authentication';
  }
  return 'General';
}

module.exports = router;
```

### Task 12.3: Service Registration Route

```javascript
// src/routes/registry.js
const express = require('express');
const router = express.Router();
const axios = require('axios');
const os = require('os');
const config = require('../config');

let registryUrl = process.env.REGISTRY_URL || null;
let serviceId = null;
let heartbeatInterval = null;

/**
 * Get local IP address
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
 * Register service with registry server
 * @param {string} regUrl - Registry server URL
 * @param {number} port - Service port
 */
async function registerWithRegistry(regUrl, port) {
  registryUrl = regUrl;
  const host = getLocalIpAddress();
  
  try {
    const response = await axios.post(`${registryUrl}/register`, {
      serviceName: 'entity-verification-api',
      serviceType: 'API_SERVER',
      host,
      port,
      version: '1.0.0',
      capabilities: [
        'user-authentication',
        'task-management',
        'file-upload',
        'e-signature',
        'prefill-data'
      ],
      metadata: {
        description: 'Entity verification and workflow management API',
        endpoints: [
          '/api/login',
          '/api/tasks',
          '/api/upload',
          '/api/esign'
        ]
      }
    });
    
    serviceId = response.data.serviceId || response.data.agentId;
    console.log(`Registered with registry. Service ID: ${serviceId}`);
    
    startHeartbeats(host, port);
    return serviceId;
  } catch (error) {
    console.error('Registry registration failed:', error.message);
    return null;
  }
}

/**
 * Start heartbeat interval
 */
function startHeartbeats(host, port) {
  if (heartbeatInterval) {
    clearInterval(heartbeatInterval);
  }
  
  heartbeatInterval = setInterval(async () => {
    try {
      await axios.post(`${registryUrl}/heartbeat`, {
        serviceId,
        agentId: serviceId,
        status: 'UP',
        host,
        port
      });
    } catch (error) {
      console.error('Heartbeat failed:', error.message);
    }
  }, 10000);
}

/**
 * Deregister from registry
 */
async function deregisterFromRegistry() {
  if (!serviceId || !registryUrl) return;
  
  if (heartbeatInterval) {
    clearInterval(heartbeatInterval);
  }
  
  try {
    await axios.post(`${registryUrl}/deregister`, {
      serviceId,
      agentId: serviceId
    });
    console.log('Deregistered from registry');
  } catch (error) {
    console.error('Deregistration failed:', error.message);
  }
}

/**
 * POST /registry/register
 * Trigger registration with registry server
 */
router.post('/register', async (req, res) => {
  const { registry_url } = req.body;
  
  if (!registry_url) {
    return res.status(400).json({
      success: false,
      error: { message: 'registry_url is required' }
    });
  }
  
  const port = req.app.get('port') || config.port;
  const result = await registerWithRegistry(registry_url, port);
  
  if (result) {
    res.status(200).json({
      success: true,
      data: { serviceId: result, registryUrl: registry_url }
    });
  } else {
    res.status(500).json({
      success: false,
      error: { message: 'Registration failed' }
    });
  }
});

/**
 * GET /registry/status
 * Get current registration status
 */
router.get('/status', (req, res) => {
  res.status(200).json({
    success: true,
    data: {
      registered: !!serviceId,
      serviceId,
      registryUrl
    }
  });
});

/**
 * POST /registry/deregister
 * Deregister from registry
 */
router.post('/deregister', async (req, res) => {
  await deregisterFromRegistry();
  serviceId = null;
  
  res.status(200).json({
    success: true,
    data: { message: 'Deregistered successfully' }
  });
});

module.exports = router;
module.exports.registerWithRegistry = registerWithRegistry;
module.exports.deregisterFromRegistry = deregisterFromRegistry;
```

### Task 12.4: Update Routes Index

Update `src/routes/index.js` to include new routes:

```javascript
// src/routes/index.js
const express = require('express');

function setupRoutes(app) {
  // Health & System routes (no /api prefix)
  app.use('/health', require('./health'));
  app.use('/api-docs', require('./apiDocs'));
  app.use('/registry', require('./registry'));
  
  // Page routes (EJS views)
  app.use('/', require('./pages'));
  
  // API routes
  app.use('/api', require('./auth'));
  app.use('/api/tasks', require('./taskManager'));
  app.use('/api/upload', require('./upload'));
  app.use('/api/esign', require('./esign'));
  app.use('/api/logger', require('./logger'));
}

module.exports = { setupRoutes };
```

---

## Part 13: Postman Collection for Integration Testing

### Task 13.1: Create Postman Collection File

```json
// postman/entity-verification-api.postman_collection.json
{
  "info": {
    "name": "Entity Verification API",
    "description": "API collection for Entity Verification workflow testing",
    "version": "1.0.0",
    "schema": "https://schema.getpostman.com/json/collection/v2.1.0/collection.json"
  },
  "variable": [
    {
      "key": "baseUrl",
      "value": "http://localhost:3000",
      "type": "string"
    },
    {
      "key": "authToken",
      "value": "",
      "type": "string"
    },
    {
      "key": "currentTaskId",
      "value": "",
      "type": "string"
    },
    {
      "key": "fileId",
      "value": "",
      "type": "string"
    },
    {
      "key": "signatureId",
      "value": "",
      "type": "string"
    }
  ],
  "item": [
    {
      "name": "Health",
      "item": [
        {
          "name": "Basic Health Check",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/health"
          }
        },
        {
          "name": "Liveness Probe",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/health/live"
          }
        },
        {
          "name": "Readiness Probe",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/health/ready"
          }
        },
        {
          "name": "Detailed Health",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/health/detailed"
          }
        }
      ]
    },
    {
      "name": "API Documentation",
      "item": [
        {
          "name": "Get API Docs",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api-docs"
          }
        },
        {
          "name": "Get OpenAPI Spec",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api-docs/openapi"
          }
        }
      ]
    },
    {
      "name": "Registry",
      "item": [
        {
          "name": "Register with Registry",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/registry/register",
            "header": [
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"registry_url\": \"http://localhost:8080\"\n}"
            }
          }
        },
        {
          "name": "Get Registration Status",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/registry/status"
          }
        },
        {
          "name": "Deregister",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/registry/deregister"
          }
        }
      ]
    },
    {
      "name": "Authentication",
      "item": [
        {
          "name": "Login",
          "event": [
            {
              "listen": "test",
              "script": {
                "exec": [
                  "var jsonData = pm.response.json();",
                  "if (jsonData.data && jsonData.data.token) {",
                  "    pm.collectionVariables.set('authToken', jsonData.data.token);",
                  "}"
                ]
              }
            }
          ],
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/login",
            "header": [
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"email\": \"control@example.com\",\n  \"password\": \"password123\"\n}"
            }
          }
        },
        {
          "name": "Get Current User",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/me",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Logout",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/logout",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        }
      ]
    },
    {
      "name": "Tasks",
      "item": [
        {
          "name": "Get All Tasks",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/tasks",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Get Current Task",
          "event": [
            {
              "listen": "test",
              "script": {
                "exec": [
                  "var jsonData = pm.response.json();",
                  "if (jsonData.data && jsonData.data.task) {",
                  "    pm.collectionVariables.set('currentTaskId', jsonData.data.task.task_id);",
                  "}"
                ]
              }
            }
          ],
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/tasks/current",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Get Task by ID",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/tasks/{{currentTaskId}}",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Submit Entity Form",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/tasks/{{currentTaskId}}/submit",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" },
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"form_data\": {\n    \"object_type\": \"individual_and_legal_entity\",\n    \"first_name\": \"John\",\n    \"last_name\": \"Doe\",\n    \"entity_name\": \"Acme Corporation\",\n    \"street_address_1\": \"123 Main Street\",\n    \"city\": \"New York\",\n    \"state\": \"NY\",\n    \"zip\": \"10001\",\n    \"country\": \"USA\"\n  }\n}"
            }
          }
        },
        {
          "name": "Complete Task",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/tasks/{{currentTaskId}}/complete",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" },
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"add_more_bo\": false\n}"
            }
          }
        },
        {
          "name": "Get Prefill Data",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/tasks/prefill/individual_and_legal_entity",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        }
      ]
    },
    {
      "name": "File Upload",
      "item": [
        {
          "name": "Upload File",
          "event": [
            {
              "listen": "test",
              "script": {
                "exec": [
                  "var jsonData = pm.response.json();",
                  "if (jsonData.data && jsonData.data.file) {",
                  "    pm.collectionVariables.set('fileId', jsonData.data.file.file_id);",
                  "}"
                ]
              }
            }
          ],
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/upload",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ],
            "body": {
              "mode": "formdata",
              "formdata": [
                { "key": "file", "type": "file", "src": "" },
                { "key": "task_id", "value": "{{currentTaskId}}", "type": "text" }
              ]
            }
          }
        },
        {
          "name": "Download File",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/upload/{{fileId}}",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Get Files for Task",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/upload/task/{{currentTaskId}}",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Delete File",
          "request": {
            "method": "DELETE",
            "url": "{{baseUrl}}/api/upload/{{fileId}}",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        }
      ]
    },
    {
      "name": "E-Signature",
      "item": [
        {
          "name": "Get All Signatures",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/esign",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Get Pending Signature",
          "request": {
            "method": "GET",
            "url": "{{baseUrl}}/api/esign/pending",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        },
        {
          "name": "Create Signature Request",
          "event": [
            {
              "listen": "test",
              "script": {
                "exec": [
                  "var jsonData = pm.response.json();",
                  "if (jsonData.data && jsonData.data.signature) {",
                  "    pm.collectionVariables.set('signatureId', jsonData.data.signature.signature_id);",
                  "}"
                ]
              }
            }
          ],
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/esign",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" },
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"signer_name\": \"John Doe\",\n  \"signer_title\": \"CEO\",\n  \"document_ids\": []\n}"
            }
          }
        },
        {
          "name": "Complete Signature",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/esign/{{signatureId}}/sign",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" },
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"signature_image\": \"data:image/png;base64,iVBORw0KGgoAAAANSUhEUg...\"\n}"
            }
          }
        },
        {
          "name": "Cancel Signature",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/esign/{{signatureId}}/cancel",
            "header": [
              { "key": "Authorization", "value": "Bearer {{authToken}}" }
            ]
          }
        }
      ]
    },
    {
      "name": "Logging",
      "item": [
        {
          "name": "Log Client Event",
          "request": {
            "method": "POST",
            "url": "{{baseUrl}}/api/logger",
            "header": [
              { "key": "Content-Type", "value": "application/json" }
            ],
            "body": {
              "mode": "raw",
              "raw": "{\n  \"level\": \"info\",\n  \"message\": \"User clicked submit button\",\n  \"context\": {\n    \"page\": \"entity-form\",\n    \"taskId\": \"{{currentTaskId}}\"\n  }\n}"
            }
          }
        },
        {
          "name": "Get Logs",
          "request": {
            "method": "GET",
            "url": {
              "raw": "{{baseUrl}}/api/logger?limit=20&level=info",
              "host": ["{{baseUrl}}"],
              "path": ["api", "logger"],
              "query": [
                { "key": "limit", "value": "20" },
                { "key": "level", "value": "info" }
              ]
            }
          }
        }
      ]
    }
  ]
}
```

### Task 13.2: Create Postman Environment File

```json
// postman/entity-verification-api.postman_environment.json
{
  "name": "Entity Verification API - Local",
  "values": [
    {
      "key": "baseUrl",
      "value": "http://localhost:3000",
      "enabled": true
    },
    {
      "key": "authToken",
      "value": "",
      "enabled": true
    },
    {
      "key": "currentTaskId",
      "value": "",
      "enabled": true
    },
    {
      "key": "fileId",
      "value": "",
      "enabled": true
    },
    {
      "key": "signatureId",
      "value": "",
      "enabled": true
    }
  ]
}
```

---

## Part 14: Sample Registration Data (10 Users with Prefill)

### Task 14.1: Complete Sample Registration File

```json
// data/registrations/sample-users.json
[
  {
    "email": "john.smith@acmecorp.com",
    "password": "SecurePass123!",
    "ecn": "ECN-001",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "John",
      "last_name": "Smith",
      "entity_name": "Acme Corporation",
      "street_address_1": "123 Main Street",
      "street_address_2": "Suite 500",
      "city": "New York",
      "state": "NY",
      "zip": "10001",
      "country": "USA",
      "tin": "123456789",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Sarah",
          "last_name": "Smith",
          "dob": "1985-03-15",
          "ownership_percentage": "35",
          "street_address_1": "456 Oak Avenue",
          "city": "Brooklyn",
          "state": "NY",
          "zip": "11201",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "maria.garcia@techstart.io",
    "password": "TechStart2024!",
    "ecn": "ECN-002",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Maria",
      "last_name": "Garcia",
      "entity_name": "TechStart Innovations LLC",
      "street_address_1": "789 Innovation Drive",
      "city": "San Francisco",
      "state": "CA",
      "zip": "94105",
      "country": "USA",
      "tin": "987654321",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Carlos",
          "last_name": "Garcia",
          "dob": "1978-07-22",
          "ownership_percentage": "50",
          "street_address_1": "101 Tech Lane",
          "city": "San Francisco",
          "state": "CA",
          "zip": "94107",
          "country": "USA"
        },
        {
          "object_type": "beneficial_owner",
          "first_name": "Elena",
          "last_name": "Rodriguez",
          "dob": "1982-11-08",
          "ownership_percentage": "25",
          "street_address_1": "202 Startup Blvd",
          "city": "Palo Alto",
          "state": "CA",
          "zip": "94301",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "robert.chen@globalfinance.com",
    "password": "Finance$ecure99",
    "ecn": "ECN-003",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Robert",
      "last_name": "Chen",
      "entity_name": "Global Finance Partners Inc",
      "street_address_1": "500 Wall Street",
      "street_address_2": "Floor 25",
      "city": "New York",
      "state": "NY",
      "zip": "10005",
      "country": "USA",
      "tin": "456789123",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Linda",
          "last_name": "Chen",
          "dob": "1975-01-30",
          "ownership_percentage": "40",
          "street_address_1": "888 Park Avenue",
          "city": "New York",
          "state": "NY",
          "zip": "10021",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "emily.johnson@greenergy.co",
    "password": "GreenEnergy2025",
    "ecn": "ECN-004",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Emily",
      "last_name": "Johnson",
      "entity_name": "GreenErgy Solutions Corp",
      "street_address_1": "1200 Solar Way",
      "city": "Austin",
      "state": "TX",
      "zip": "78701",
      "country": "USA",
      "tin": "321654987",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Michael",
          "last_name": "Johnson",
          "dob": "1980-05-12",
          "ownership_percentage": "60",
          "street_address_1": "2400 Renewable Road",
          "city": "Austin",
          "state": "TX",
          "zip": "78702",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "david.williams@meditech.health",
    "password": "MediTech@2024",
    "ecn": "ECN-005",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "David",
      "last_name": "Williams",
      "entity_name": "MediTech Health Systems LLC",
      "street_address_1": "3000 Medical Center Drive",
      "street_address_2": "Building A",
      "city": "Boston",
      "state": "MA",
      "zip": "02115",
      "country": "USA",
      "tin": "654321789",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Jennifer",
          "last_name": "Williams",
          "dob": "1983-09-25",
          "ownership_percentage": "45",
          "street_address_1": "150 Beacon Street",
          "city": "Boston",
          "state": "MA",
          "zip": "02116",
          "country": "USA"
        },
        {
          "object_type": "beneficial_owner",
          "first_name": "Thomas",
          "last_name": "Baker",
          "dob": "1970-12-03",
          "ownership_percentage": "30",
          "street_address_1": "75 Cambridge Road",
          "city": "Cambridge",
          "state": "MA",
          "zip": "02139",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "sophia.martinez@retailpro.net",
    "password": "Retail#Pro456",
    "ecn": "ECN-006",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Sophia",
      "last_name": "Martinez",
      "entity_name": "RetailPro Enterprises Inc",
      "street_address_1": "4500 Commerce Boulevard",
      "city": "Chicago",
      "state": "IL",
      "zip": "60601",
      "country": "USA",
      "tin": "789123456",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Antonio",
          "last_name": "Martinez",
          "dob": "1977-04-18",
          "ownership_percentage": "55",
          "street_address_1": "1000 Michigan Avenue",
          "city": "Chicago",
          "state": "IL",
          "zip": "60605",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "james.brown@constructmax.build",
    "password": "BuildStrong789!",
    "ecn": "ECN-007",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "James",
      "last_name": "Brown",
      "entity_name": "ConstructMax Builders LLC",
      "street_address_1": "6000 Industrial Park Way",
      "city": "Denver",
      "state": "CO",
      "zip": "80202",
      "country": "USA",
      "tin": "147258369",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Patricia",
          "last_name": "Brown",
          "dob": "1979-06-30",
          "ownership_percentage": "50",
          "street_address_1": "250 Mountain View Road",
          "city": "Denver",
          "state": "CO",
          "zip": "80203",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "amanda.wilson@foodcraft.co",
    "password": "FoodCraft@2025",
    "ecn": "ECN-008",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Amanda",
      "last_name": "Wilson",
      "entity_name": "FoodCraft Gourmet Inc",
      "street_address_1": "7800 Culinary Lane",
      "city": "Seattle",
      "state": "WA",
      "zip": "98101",
      "country": "USA",
      "tin": "258369147",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Kevin",
          "last_name": "Wilson",
          "dob": "1981-02-14",
          "ownership_percentage": "40",
          "street_address_1": "500 Pike Street",
          "city": "Seattle",
          "state": "WA",
          "zip": "98102",
          "country": "USA"
        },
        {
          "object_type": "beneficial_owner",
          "first_name": "Nancy",
          "last_name": "Lee",
          "dob": "1984-08-21",
          "ownership_percentage": "35",
          "street_address_1": "120 Harbor View",
          "city": "Bellevue",
          "state": "WA",
          "zip": "98004",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "christopher.taylor@logistics.express",
    "password": "Express$hip123",
    "ecn": "ECN-009",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Christopher",
      "last_name": "Taylor",
      "entity_name": "Logistics Express Corp",
      "street_address_1": "9000 Distribution Center Road",
      "street_address_2": "Warehouse District",
      "city": "Atlanta",
      "state": "GA",
      "zip": "30301",
      "country": "USA",
      "tin": "369147258",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Michelle",
          "last_name": "Taylor",
          "dob": "1976-10-05",
          "ownership_percentage": "65",
          "street_address_1": "1500 Peachtree Street",
          "city": "Atlanta",
          "state": "GA",
          "zip": "30309",
          "country": "USA"
        }
      ]
    }
  },
  {
    "email": "jessica.anderson@creativemedia.studio",
    "password": "Creative#Media99",
    "ecn": "ECN-010",
    "prefill_data": {
      "object_type": "individual_and_legal_entity",
      "first_name": "Jessica",
      "last_name": "Anderson",
      "entity_name": "Creative Media Studios LLC",
      "trust_name": "Anderson Family Trust",
      "street_address_1": "1100 Hollywood Boulevard",
      "street_address_2": "Studio 42",
      "city": "Los Angeles",
      "state": "CA",
      "zip": "90028",
      "country": "USA",
      "tin": "951753852",
      "related_parties": [
        {
          "object_type": "beneficial_owner",
          "first_name": "Ryan",
          "last_name": "Anderson",
          "dob": "1988-04-12",
          "ownership_percentage": "30",
          "street_address_1": "2000 Sunset Boulevard",
          "city": "Los Angeles",
          "state": "CA",
          "zip": "90027",
          "country": "USA"
        },
        {
          "object_type": "beneficial_owner",
          "first_name": "Stephanie",
          "last_name": "Moore",
          "dob": "1990-07-19",
          "ownership_percentage": "25",
          "street_address_1": "850 Beverly Drive",
          "city": "Beverly Hills",
          "state": "CA",
          "zip": "90210",
          "country": "USA"
        },
        {
          "object_type": "beneficial_owner",
          "first_name": "Daniel",
          "last_name": "Kim",
          "dob": "1985-11-28",
          "ownership_percentage": "20",
          "street_address_1": "3300 Wilshire Boulevard",
          "city": "Los Angeles",
          "state": "CA",
          "zip": "90010",
          "country": "USA"
        }
      ]
    }
  }
]
```

### Task 14.2: Enhanced Seed Script for Sample Data

```javascript
// scripts/seed-all-users.js
const fs = require('fs').promises;
const path = require('path');
const bcrypt = require('bcryptjs');
const { initDb, getDb, saveDb, generateId } = require('../src/config/database');

async function seedAllUsers() {
  console.log('Starting comprehensive user seed...\n');
  
  try {
    await initDb();
    const db = getDb();
    
    // Load sample users from file
    const sampleUsersPath = path.join(
      process.cwd(), 
      'data', 
      'registrations', 
      'sample-users.json'
    );
    
    const fileContent = await fs.readFile(sampleUsersPath, 'utf-8');
    const sampleUsers = JSON.parse(fileContent);
    
    console.log(`Found ${sampleUsers.length} users to seed\n`);
    
    let created = 0;
    let skipped = 0;
    
    for (const userData of sampleUsers) {
      const existing = db.data.users.find(
        u => u.email.toLowerCase() === userData.email.toLowerCase()
      );
      
      if (existing) {
        console.log(`  ⏭ Skipped: ${userData.email} (already exists)`);
        skipped++;
        continue;
      }
      
      // Create user
      const passwordHash = await bcrypt.hash(userData.password, 10);
      const userId = generateId();
      
      const newUser = {
        user_id: userId,
        email: userData.email,
        password_hash: passwordHash,
        ecn: userData.ecn,
        status: 'active',
        created_at: new Date().toISOString(),
        last_login_at: null
      };
      
      db.data.users.push(newUser);
      console.log(`  ✅ Created user: ${userData.email}`);
      
      // Store prefill data
      if (userData.prefill_data) {
        const existingPrefill = db.data.prefillData.find(
          p => p.ecn?.ecn_value === userData.ecn
        );
        
        if (!existingPrefill) {
          db.data.prefillData.push({
            ...userData.prefill_data,
            ecn: { ecn_value: userData.ecn, status: 'active' }
          });
          console.log(`     ↳ Prefill data added for ECN: ${userData.ecn}`);
        }
      }
      
      // Create initial tasks
      const taskTypes = [
        { type: 'UPDATE_ENTITY_FORM', objectType: 'individual_and_legal_entity' },
        { type: 'UPLOAD_ENTITY_DOC', objectType: 'individual_and_legal_entity' },
        { type: 'UPDATE_CONTROL_FORM', objectType: 'control_individual' },
        { type: 'UPLOAD_CONTROL_DOC', objectType: 'control_individual' },
        { type: 'UPDATE_BENEFICIAL_FORM', objectType: 'beneficial_owner' },
        { type: 'UPLOAD_BENEFICIAL_DOC', objectType: 'beneficial_owner' }
      ];
      
      taskTypes.forEach((taskDef, index) => {
        db.data.tasks.push({
          task_id: generateId(),
          user_id: userId,
          ecn: userData.ecn,
          task_type: taskDef.type,
          object_type: taskDef.objectType,
          status: index === 0 ? 'pending' : 'locked',
          form_data: null,
          documents: [],
          created_at: new Date().toISOString(),
          updated_at: new Date().toISOString()
        });
      });
      console.log(`     ↳ Created 6 tasks for workflow`);
      
      created++;
    }
    
    await saveDb();
    
    console.log('\n--- Seed Summary ---');
    console.log(`Total users processed: ${sampleUsers.length}`);
    console.log(`Created: ${created}`);
    console.log(`Skipped: ${skipped}`);
    
    console.log('\n--- Test Credentials ---');
    sampleUsers.forEach((u, i) => {
      console.log(`\nUser ${i + 1}:`);
      console.log(`  Email: ${u.email}`);
      console.log(`  Password: ${u.password}`);
      console.log(`  ECN: ${u.ecn}`);
      console.log(`  Entity: ${u.prefill_data?.entity_name || 'N/A'}`);
    });
    
    console.log('\n✅ Seed completed successfully!');
    
  } catch (error) {
    console.error('Seed failed:', error);
    process.exit(1);
  }
}

seedAllUsers();
```

### Task 14.3: Update Package.json with New Scripts

```json
{
  "scripts": {
    "start": "node src/server.js",
    "dev": "nodemon src/server.js",
    "seed": "node scripts/seed.js",
    "seed:all": "node scripts/seed-all-users.js",
    "test": "jest --coverage",
    "test:watch": "jest --watch",
    "lint": "eslint src/ tests/",
    "lint:fix": "eslint src/ tests/ --fix",
    "postman:export": "node scripts/export-postman.js"
  }
}
```

---

## Updated Summary

This API server project now provides:

### Core Features
1. **Authentication**: Token-based login/logout with session management
2. **Task Management**: Full workflow with sequential task unlocking and BO loops
3. **File Upload**: PDF/PNG/JPG support with validation
4. **E-Signature**: Digital signature capture and storage
5. **Prefill Data**: ECN-based data retrieval for form pre-population
6. **Batch Registration**: JSON-based user bulk registration
7. **Logging**: Client and server-side request logging
8. **EJS Views**: Login, Dashboard, and E-Sign pages

### New Features (Part 12-14)
9. **Health Check Endpoints**:
   - `/health` - Basic health
   - `/health/live` - Kubernetes liveness probe
   - `/health/ready` - Kubernetes readiness probe
   - `/health/detailed` - Full metrics and system info

10. **API Documentation**:
    - `/api-docs` - Complete API endpoint listing
    - `/api-docs/openapi` - OpenAPI 3.0 specification

11. **Service Registry Integration**:
    - `/registry/register` - Register with registry server
    - `/registry/status` - Check registration status
    - `/registry/deregister` - Deregister from registry

12. **Postman Collection**: Complete collection for integration testing

13. **Sample Data**: 10 complete user registrations with prefill data

### Quick Start

```bash
# Install dependencies
npm install

# Seed sample users (10 users with prefill data)
npm run seed:all

# Start development server
npm run dev

# Server endpoints:
# - http://localhost:3000/health
# - http://localhost:3000/api-docs
# - http://localhost:3000/registry/status
```

### Test Credentials (First 3)

| Email | Password | ECN | Entity |
|-------|----------|-----|--------|
| john.smith@acmecorp.com | SecurePass123! | ECN-001 | Acme Corporation |
| maria.garcia@techstart.io | TechStart2024! | ECN-002 | TechStart Innovations LLC |
| robert.chen@globalfinance.com | Finance$ecure99 | ECN-003 | Global Finance Partners Inc |

### Service Registration

To register with a registry server:
```bash
curl -X POST http://localhost:3000/registry/register \
  -H "Content-Type: application/json" \
  -d '{"registry_url": "http://localhost:8080"}'
```
```
```

