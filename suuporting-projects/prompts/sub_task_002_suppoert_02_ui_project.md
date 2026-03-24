# AI Prompt: React UI Project with Custom UI Library

## Overview

Create a React UI application using the custom UI component library from `suppoert_01_ui_lib.md`. This project implements a multi-step business workflow for entity verification, beneficial owner declaration, document upload, and e-signature.

**Tech Stack:**
- React 18+ (JavaScript/JSX - NO TypeScript)
- Webpack 5 for bundling
- Redux + Redux Saga for state management and API calls
- React Router for navigation
- **react-jsonschema-form (RJSF)** for dynamic form rendering
- **AJV (Another JSON Validator)** with ajv-errors for schema validation
- Custom UI Library (from suppoert_01_ui_lib.md)
- ESLint for code quality
- React Testing Library for unit tests

**Schema-Driven Architecture:**
- JSON Schema for form structure and validation rules
- UI Schema for layout, ordering, and widget configuration
- Centralized schema definitions in `person_definitions.json`
- Dynamic form rendering based on `object_type` discriminator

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
mkdir entity-verification-app
cd entity-verification-app

# Initialize npm
npm init -y

# Install React and core dependencies
npm install react react-dom react-router-dom
npm install @reduxjs/toolkit react-redux redux-saga
npm install ui-lib  # Custom UI library from suppoert_01_ui_lib

# Install RJSF (React JSON Schema Form) and AJV
npm install @rjsf/core @rjsf/utils @rjsf/validator-ajv8
npm install ajv ajv-errors ajv-formats

# Install Webpack and build tools
npm install --save-dev webpack webpack-cli webpack-dev-server
npm install --save-dev html-webpack-plugin mini-css-extract-plugin
npm install --save-dev css-loader sass sass-loader style-loader
npm install --save-dev babel-loader @babel/core @babel/preset-react @babel/preset-env

# Install development tools
npm install --save-dev eslint eslint-plugin-react eslint-plugin-react-hooks
npm install --save-dev @testing-library/react @testing-library/jest-dom jest
npm install --save-dev jest-environment-jsdom
```

### Project Structure

```
entity-verification-app/
├── public/
│   └── index.html
├── src/
│   ├── schemas/
│   │   ├── person_definitions.json
│   │   ├── form_data_schema.json
│   │   ├── form_object_schema.json
│   │   ├── task_schema.json
│   │   ├── task_list_api_schema.json
│   │   ├── uiSchemas/
│   │   │   ├── entityFormUiSchema.js
│   │   │   ├── controlIndividualUiSchema.js
│   │   │   ├── beneficialOwnerUiSchema.js
│   │   │   └── index.js
│   │   └── index.js
│   ├── components/
│   │   ├── common/
│   │   │   ├── PageContainer/
│   │   │   ├── RouterContainer/
│   │   │   ├── PageLayout/
│   │   │   ├── HeaderComponent/
│   │   │   ├── FooterComponent/
│   │   │   ├── PageBody/
│   │   │   ├── FormContainer/
│   │   │   ├── FormButtons/
│   │   │   └── index.js
│   │   ├── rjsf/
│   │   │   ├── templates/
│   │   │   │   ├── DynamicGravityTemplate.jsx
│   │   │   │   ├── RobustTemplate.jsx
│   │   │   │   └── index.js
│   │   │   ├── widgets/
│   │   │   │   ├── CustomSSNWidget.jsx
│   │   │   │   ├── CustomEINWidget.jsx
│   │   │   │   ├── CustomDOBWidget.jsx
│   │   │   │   ├── CustomZipCodeWidget.jsx
│   │   │   │   ├── CustomPercentWidget.jsx
│   │   │   │   └── index.js
│   │   │   ├── fields/
│   │   │   │   ├── AddressField.jsx
│   │   │   │   ├── NameField.jsx
│   │   │   │   ├── TinField.jsx
│   │   │   │   ├── GovtIdField.jsx
│   │   │   │   └── index.js
│   │   │   ├── SchemaForm.jsx
│   │   │   └── index.js
│   │   ├── forms/
│   │   │   ├── EntityAndIndividualForm/
│   │   │   ├── ControlIndividualForm/
│   │   │   ├── BeneficialOwnerForm/
│   │   │   └── index.js
│   │   ├── upload/
│   │   │   ├── UploadDocumentForm/
│   │   │   ├── RequiredDocList/
│   │   │   ├── UploadedFileList/
│   │   │   ├── UploadFileModal/
│   │   │   ├── ConfirmUploadModal/
│   │   │   ├── CancelUploadModal/
│   │   │   ├── UploadSuccessModal/
│   │   │   └── index.js
│   │   ├── esign/
│   │   │   ├── EsignDocumentForm/
│   │   │   └── index.js
│   │   ├── dashboard/
│   │   │   ├── Dashboard/
│   │   │   ├── DashboardHeader/
│   │   │   ├── DashboardBody/
│   │   │   ├── TaskList/
│   │   │   ├── ToDoTaskCard/
│   │   │   ├── DoneTaskCard/
│   │   │   └── index.js
│   │   └── index.js
│   ├── pages/
│   │   ├── LoginPage/
│   │   ├── DashboardPage/
│   │   ├── EntityInfoPage/
│   │   ├── ControlIndividualPage/
│   │   ├── BeneficialOwnerPage/
│   │   ├── UploadDocumentPage/
│   │   ├── EsignDocumentPage/
│   │   ├── ThankYouPage/
│   │   ├── LogoutPage/
│   │   ├── DeclineEsignPage/
│   │   ├── NeedMoreInfoPage/
│   │   ├── ErrorPage/
│   │   ├── SessionTimeoutPage/
│   │   └── index.js
│   ├── store/
│   │   ├── slices/
│   │   │   ├── authSlice.js
│   │   │   ├── taskSlice.js
│   │   │   ├── formSlice.js
│   │   │   ├── uploadSlice.js
│   │   │   └── index.js
│   │   ├── sagas/
│   │   │   ├── authSaga.js
│   │   │   ├── formSaga.js
│   │   │   ├── taskSaga.js
│   │   │   ├── uploadSaga.js
│   │   │   └── rootSaga.js
│   │   ├── selectors/
│   │   │   └── index.js
│   │   └── index.js
│   ├── hooks/
│   │   ├── useSessionTimeout.js
│   │   ├── useApiCall.js
│   │   └── index.js
│   ├── utils/
│   │   ├── validators.js
│   │   ├── formatters.js
│   │   ├── constants.js
│   │   ├── enums.js
│   │   ├── apiClient.js
│   │   └── index.js
│   ├── routes/
│   │   ├── AppRoutes.jsx
│   │   ├── ProtectedRoute.jsx
│   │   └── index.js
│   ├── styles/
│   │   ├── _variables.scss
│   │   ├── _mixins.scss
│   │   └── main.scss
│   ├── App.jsx
│   └── index.js
├── webpack.config.js
├── babel.config.js
├── .eslintrc.js
├── jest.config.js
└── package.json
```

---

## Part 1: Configuration Files

### Task 1.1: Webpack Configuration

```javascript
// webpack.config.js
const path = require('path');
const HtmlWebpackPlugin = require('html-webpack-plugin');
const MiniCssExtractPlugin = require('mini-css-extract-plugin');

const isDev = process.env.NODE_ENV !== 'production';

module.exports = {
  entry: './src/index.js',
  output: {
    path: path.resolve(__dirname, 'dist'),
    filename: isDev ? '[name].js' : '[name].[contenthash].js',
    publicPath: '/',
    clean: true
  },
  mode: isDev ? 'development' : 'production',
  devtool: isDev ? 'source-map' : false,
  devServer: {
    port: 3000,
    hot: true,
    historyApiFallback: true,
    open: true
  },
  module: {
    rules: [
      {
        test: /\.(js|jsx)$/,
        exclude: /node_modules/,
        use: 'babel-loader'
      },
      {
        test: /\.scss$/,
        use: [
          isDev ? 'style-loader' : MiniCssExtractPlugin.loader,
          'css-loader',
          'sass-loader'
        ]
      },
      {
        test: /\.css$/,
        use: [
          isDev ? 'style-loader' : MiniCssExtractPlugin.loader,
          'css-loader'
        ]
      },
      {
        test: /\.(png|jpg|jpeg|gif|svg)$/,
        type: 'asset/resource'
      }
    ]
  },
  resolve: {
    extensions: ['.js', '.jsx'],
    alias: {
      '@components': path.resolve(__dirname, 'src/components'),
      '@pages': path.resolve(__dirname, 'src/pages'),
      '@store': path.resolve(__dirname, 'src/store'),
      '@utils': path.resolve(__dirname, 'src/utils'),
      '@hooks': path.resolve(__dirname, 'src/hooks'),
      '@routes': path.resolve(__dirname, 'src/routes'),
      '@styles': path.resolve(__dirname, 'src/styles')
    }
  },
  plugins: [
    new HtmlWebpackPlugin({
      template: './public/index.html',
      filename: 'index.html'
    }),
    new MiniCssExtractPlugin({
      filename: isDev ? '[name].css' : '[name].[contenthash].css'
    })
  ]
};
```

### Task 1.2: Babel Configuration

```javascript
// babel.config.js
module.exports = {
  presets: [
    ['@babel/preset-env', { targets: { browsers: ['last 2 versions'] } }],
    ['@babel/preset-react', { runtime: 'automatic' }]
  ]
};
```

### Task 1.3: ESLint Configuration

```javascript
// .eslintrc.js
module.exports = {
  env: {
    browser: true,
    es2021: true,
    jest: true
  },
  extends: [
    'eslint:recommended',
    'plugin:react/recommended',
    'plugin:react-hooks/recommended'
  ],
  parserOptions: {
    ecmaFeatures: { jsx: true },
    ecmaVersion: 'latest',
    sourceType: 'module'
  },
  plugins: ['react', 'react-hooks'],
  settings: {
    react: { version: 'detect' }
  },
  rules: {
    'max-len': ['error', { code: 120 }],
    'max-lines-per-function': ['error', { max: 75 }],
    'max-lines': ['error', { max: 250 }],
    'react/prop-types': 'warn',
    'react/react-in-jsx-scope': 'off',
    'no-unused-vars': 'warn'
  }
};
```

### Task 1.4: Jest Configuration

```javascript
// jest.config.js
module.exports = {
  testEnvironment: 'jsdom',
  setupFilesAfterEnv: ['<rootDir>/src/setupTests.js'],
  moduleNameMapper: {
    '^@components/(.*)$': '<rootDir>/src/components/$1',
    '^@pages/(.*)$': '<rootDir>/src/pages/$1',
    '^@store/(.*)$': '<rootDir>/src/store/$1',
    '^@utils/(.*)$': '<rootDir>/src/utils/$1',
    '^@hooks/(.*)$': '<rootDir>/src/hooks/$1',
    '\\.(scss|css)$': 'identity-obj-proxy'
  },
  collectCoverageFrom: ['src/**/*.{js,jsx}', '!src/index.js']
};
```

---

## Part 2: Utilities and Constants

### Task 2.1: Enums

```javascript
// src/utils/enums.js

export const US_STATES = Object.freeze({
  AL: 'Alabama', AK: 'Alaska', AZ: 'Arizona', AR: 'Arkansas',
  CA: 'California', CO: 'Colorado', CT: 'Connecticut', DE: 'Delaware',
  FL: 'Florida', GA: 'Georgia', HI: 'Hawaii', ID: 'Idaho',
  IL: 'Illinois', IN: 'Indiana', IA: 'Iowa', KS: 'Kansas',
  KY: 'Kentucky', LA: 'Louisiana', ME: 'Maine', MD: 'Maryland',
  MA: 'Massachusetts', MI: 'Michigan', MN: 'Minnesota', MS: 'Mississippi',
  MO: 'Missouri', MT: 'Montana', NE: 'Nebraska', NV: 'Nevada',
  NH: 'New Hampshire', NJ: 'New Jersey', NM: 'New Mexico', NY: 'New York',
  NC: 'North Carolina', ND: 'North Dakota', OH: 'Ohio', OK: 'Oklahoma',
  OR: 'Oregon', PA: 'Pennsylvania', RI: 'Rhode Island', SC: 'South Carolina',
  SD: 'South Dakota', TN: 'Tennessee', TX: 'Texas', UT: 'Utah',
  VT: 'Vermont', VA: 'Virginia', WA: 'Washington', WV: 'West Virginia',
  WI: 'Wisconsin', WY: 'Wyoming', DC: 'District of Columbia'
});

export const ENTITY_TITLES = Object.freeze({
  CEO: 'Chief Executive Officer',
  CFO: 'Chief Financial Officer',
  COO: 'Chief Operating Officer',
  CTO: 'Chief Technology Officer',
  PRESIDENT: 'President',
  VICE_PRESIDENT: 'Vice President',
  SECRETARY: 'Secretary',
  TREASURER: 'Treasurer',
  DIRECTOR: 'Director',
  MEMBER: 'Member',
  MANAGER: 'Manager',
  PARTNER: 'Partner',
  OWNER: 'Owner',
  OTHER: 'Other'
});

export const ENTITY_TYPES = Object.freeze({
  LLC: 'Limited Liability Company (LLC)',
  LLP: 'Limited Liability Partnership (LLP)',
  LP: 'Limited Partnership (LP)',
  GENERAL_PARTNERSHIP: 'General Partnership',
  CORP_C: 'Corporation (C-Corp)',
  CORP_S: 'Corporation (S-Corp)',
  SOLE_PROPRIETOR: 'Sole Proprietorship'
});

export const IDENTITY_OPTIONS = Object.freeze({
  SSN: 'Yes, I have US SSN',
  EIN: 'Yes, I have US EIN',
  OTHER: 'No, I don\'t have any US issued SSN/EIN'
});

export const BENEFICIAL_OWNER_TYPES = Object.freeze({
  INDIVIDUAL: 'Individual',
  TRUSTEE_INDIVIDUAL: 'Trustee Individual',
  TRUST_NON_INDIVIDUAL: 'Trust Non-individual'
});

export const MORE_BO_OPTIONS = Object.freeze({
  YES: 'Yes, I have',
  NO: 'No, I do not'
});

export const NO_BO_REASONS = Object.freeze({
  SOLE: 'I am the sole beneficial owner',
  LESS_THAN_25: 'No individual owns more than 25%',
  OTHER: 'Other reasons'
});

export const TASK_STATUS = Object.freeze({
  TODO: 'todo',
  IN_PROGRESS: 'in_progress',
  DONE: 'done'
});

export const COUNTRIES = Object.freeze({
  US: 'United States', CA: 'Canada', MX: 'Mexico', GB: 'United Kingdom',
  DE: 'Germany', FR: 'France', IT: 'Italy', ES: 'Spain',
  JP: 'Japan', CN: 'China', IN: 'India', AU: 'Australia',
  BR: 'Brazil', KR: 'South Korea', NL: 'Netherlands', CH: 'Switzerland',
  SE: 'Sweden', NO: 'Norway', DK: 'Denmark', FI: 'Finland',
  IE: 'Ireland', BE: 'Belgium', AT: 'Austria', PT: 'Portugal',
  GR: 'Greece', PL: 'Poland', RU: 'Russia', ZA: 'South Africa',
  SG: 'Singapore', HK: 'Hong Kong', NZ: 'New Zealand', AE: 'United Arab Emirates'
});
```

### Task 2.2: Constants

```javascript
// src/utils/constants.js

export const ROUTES = Object.freeze({
  LOGIN: '/login',
  DASHBOARD: '/dashboard',
  ENTITY_INFO: '/entity-info',
  CONTROL_INDIVIDUAL: '/control-individual',
  BENEFICIAL_OWNER: '/beneficial-owner',
  UPLOAD_DOCUMENT: '/upload-document',
  ESIGN_DOCUMENT: '/esign-document',
  THANK_YOU: '/thank-you',
  LOGOUT: '/logout',
  DECLINE_ESIGN: '/decline-esign',
  NEED_MORE_INFO: '/need-more-info',
  ERROR: '/error',
  SESSION_TIMEOUT: '/session-timeout'
});

export const API_ENDPOINTS = Object.freeze({
  LOGIN: '/api/auth/login',
  LOGOUT: '/api/auth/logout',
  GET_TASKS: '/api/tasks',
  GET_FORM_DATA: '/api/form',
  POST_FORM_DATA: '/api/form',
  UPLOAD_FILE: '/api/upload',
  GET_UPLOADED_FILES: '/api/files',
  ESIGN: '/api/esign'
});

export const SESSION_TIMEOUT_MS = 5 * 60 * 1000; // 5 minutes

export const VALIDATION_RULES = Object.freeze({
  FIRST_NAME: { min: 3, max: 15 },
  MIDDLE_NAME: { min: 1, max: 1 },
  LAST_NAME: { min: 3, max: 24 },
  ADDRESS_LINE: { min: 3, max: 20 },
  CITY: { min: 3, max: 20 },
  ZIPCODE: { min: 5, max: 9 },
  SSN: { min: 3, max: 12 },
  EIN: { min: 3, max: 12 },
  GOVT_ID: { min: 3, max: 40 }
});

export const ERROR_MESSAGES = Object.freeze({
  REQUIRED: 'This field is required',
  MIN_LENGTH: (min) => `Minimum ${min} characters required`,
  MAX_LENGTH: (max) => `Maximum ${max} characters allowed`,
  INVALID_SSN: 'Invalid SSN format',
  INVALID_EIN: 'Invalid EIN format',
  INVALID_EMAIL: 'Invalid email address',
  INVALID_CREDENTIALS: 'Invalid username or password',
  API_ERROR: 'An error occurred. Please try again.',
  SESSION_EXPIRED: 'Your session has expired. Please log in again.'
});
```

### Task 2.3: Validators

```javascript
// src/utils/validators.js
import { VALIDATION_RULES, ERROR_MESSAGES } from './constants';

/**
 * Creates a required field validator
 * @param {string} message - Custom error message
 * @returns {Function} Validator function
 */
export const required = (message = ERROR_MESSAGES.REQUIRED) => {
  return (value) => {
    if (!value && value !== 0) return [message];
    if (typeof value === 'string' && !value.trim()) return [message];
    return [];
  };
};

/**
 * Creates a minimum length validator
 * @param {number} min - Minimum length
 * @param {string} message - Custom error message
 * @returns {Function} Validator function
 */
export const minLength = (min, message) => {
  const errorMsg = message || ERROR_MESSAGES.MIN_LENGTH(min);
  return (value) => {
    if (!value) return [];
    return String(value).length < min ? [errorMsg] : [];
  };
};

/**
 * Creates a maximum length validator
 * @param {number} max - Maximum length
 * @param {string} message - Custom error message
 * @returns {Function} Validator function
 */
export const maxLength = (max, message) => {
  const errorMsg = message || ERROR_MESSAGES.MAX_LENGTH(max);
  return (value) => {
    if (!value) return [];
    return String(value).length > max ? [errorMsg] : [];
  };
};

/**
 * Creates a length range validator
 * @param {number} min - Minimum length
 * @param {number} max - Maximum length
 * @returns {Function} Validator function
 */
export const lengthRange = (min, max) => {
  return (value) => {
    const minErrors = minLength(min)(value);
    const maxErrors = maxLength(max)(value);
    return [...minErrors, ...maxErrors];
  };
};

/**
 * Validates SSN format
 * @param {string} value - SSN value
 * @returns {Array} Error messages
 */
export const validateSSN = (value) => {
  if (!value) return [];
  const digits = String(value).replace(/\D/g, '');
  if (digits.length < VALIDATION_RULES.SSN.min) {
    return [ERROR_MESSAGES.MIN_LENGTH(VALIDATION_RULES.SSN.min)];
  }
  if (digits.length > 9) {
    return [ERROR_MESSAGES.INVALID_SSN];
  }
  if (/^0{3}|^666|^9/.test(digits)) {
    return [ERROR_MESSAGES.INVALID_SSN];
  }
  return [];
};

/**
 * Validates EIN format
 * @param {string} value - EIN value
 * @returns {Array} Error messages
 */
export const validateEIN = (value) => {
  if (!value) return [];
  const digits = String(value).replace(/\D/g, '');
  if (digits.length < VALIDATION_RULES.EIN.min) {
    return [ERROR_MESSAGES.MIN_LENGTH(VALIDATION_RULES.EIN.min)];
  }
  if (digits.length > 9) {
    return [ERROR_MESSAGES.INVALID_EIN];
  }
  return [];
};

/**
 * Validates zipcode format
 * @param {string} value - Zipcode value
 * @returns {Array} Error messages
 */
export const validateZipcode = (value) => {
  if (!value) return [];
  const digits = String(value).replace(/\D/g, '');
  const { min, max } = VALIDATION_RULES.ZIPCODE;
  if (digits.length < min || digits.length > max) {
    return [`Zipcode must be between ${min} and ${max} digits`];
  }
  return [];
};

/**
 * Composes multiple validators
 * @param  {...Function} validators - Validator functions
 * @returns {Function} Combined validator
 */
export const compose = (...validators) => {
  return (value) => validators.flatMap((v) => v(value));
};

/**
 * Creates first name validator
 * @returns {Function} Validator function
 */
export const validateFirstName = () => {
  const { min, max } = VALIDATION_RULES.FIRST_NAME;
  return compose(required(), lengthRange(min, max));
};

/**
 * Creates last name validator
 * @returns {Function} Validator function
 */
export const validateLastName = () => {
  const { min, max } = VALIDATION_RULES.LAST_NAME;
  return compose(required(), lengthRange(min, max));
};

/**
 * Creates optional middle name validator
 * @returns {Function} Validator function
 */
export const validateMiddleName = () => {
  const { min, max } = VALIDATION_RULES.MIDDLE_NAME;
  return (value) => {
    if (!value) return [];
    return lengthRange(min, max)(value);
  };
};
```

### Task 2.4: Formatters

```javascript
// src/utils/formatters.js

/**
 * Formats SSN with dashes
 * @param {string} value - SSN digits
 * @param {boolean} masked - Whether to mask first 5 digits
 * @returns {string} Formatted SSN
 */
export const formatSSN = (value, masked = false) => {
  const digits = String(value || '').replace(/\D/g, '').slice(0, 9);
  if (digits.length <= 3) return digits;
  if (digits.length <= 5) return `${digits.slice(0, 3)}-${digits.slice(3)}`;
  const formatted = `${digits.slice(0, 3)}-${digits.slice(3, 5)}-${digits.slice(5)}`;
  if (masked && digits.length === 9) {
    return `***-**-${digits.slice(5)}`;
  }
  return formatted;
};

/**
 * Formats EIN with dash
 * @param {string} value - EIN digits
 * @returns {string} Formatted EIN
 */
export const formatEIN = (value) => {
  const digits = String(value || '').replace(/\D/g, '').slice(0, 9);
  if (digits.length <= 2) return digits;
  return `${digits.slice(0, 2)}-${digits.slice(2)}`;
};

/**
 * Formats zipcode
 * @param {string} value - Zipcode digits
 * @param {boolean} extended - Whether to allow ZIP+4 format
 * @returns {string} Formatted zipcode
 */
export const formatZipcode = (value, extended = false) => {
  const digits = String(value || '').replace(/\D/g, '').slice(0, extended ? 9 : 5);
  if (!extended || digits.length <= 5) return digits;
  return `${digits.slice(0, 5)}-${digits.slice(5)}`;
};

/**
 * Formats date for display
 * @param {Date|string} date - Date to format
 * @returns {string} Formatted date
 */
export const formatDate = (date) => {
  if (!date) return '';
  const d = new Date(date);
  return d.toLocaleDateString('en-US', {
    year: 'numeric',
    month: 'long',
    day: 'numeric'
  });
};

/**
 * Formats percentage value
 * @param {number} value - Percentage value
 * @param {number} decimals - Decimal places
 * @returns {string} Formatted percentage
 */
export const formatPercentage = (value, decimals = 2) => {
  if (value === null || value === undefined) return '';
  return `${Number(value).toFixed(decimals)}%`;
};

/**
 * Capitalizes first letter of each word
 * @param {string} str - String to capitalize
 * @returns {string} Capitalized string
 */
export const capitalizeWords = (str) => {
  if (!str) return '';
  return str.replace(/\b\w/g, (char) => char.toUpperCase());
};

/**
 * Truncates text with ellipsis
 * @param {string} text - Text to truncate
 * @param {number} maxLength - Maximum length
 * @returns {string} Truncated text
 */
export const truncateText = (text, maxLength = 50) => {
  if (!text || text.length <= maxLength) return text;
  return `${text.slice(0, maxLength)}...`;
};
```

### Task 2.5: API Client

```javascript
// src/utils/apiClient.js

const BASE_URL = process.env.REACT_APP_API_URL || '/api';

/**
 * Creates request headers
 * @returns {Object} Headers object
 */
const createHeaders = () => {
  const headers = {
    'Content-Type': 'application/json'
  };
  const token = sessionStorage.getItem('authToken');
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  return headers;
};

/**
 * Handles API response
 * @param {Response} response - Fetch response
 * @returns {Promise} Parsed response data
 */
const handleResponse = async (response) => {
  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    const error = new Error(data.message || 'API Error');
    error.status = response.status;
    error.data = data;
    throw error;
  }
  return data;
};

/**
 * Makes GET request
 * @param {string} endpoint - API endpoint
 * @param {Object} params - Query parameters
 * @returns {Promise} Response data
 */
export const get = async (endpoint, params = {}) => {
  const url = new URL(`${BASE_URL}${endpoint}`);
  Object.entries(params).forEach(([key, value]) => {
    if (value !== undefined && value !== null) {
      url.searchParams.append(key, value);
    }
  });
  const response = await fetch(url.toString(), {
    method: 'GET',
    headers: createHeaders()
  });
  return handleResponse(response);
};

/**
 * Makes POST request
 * @param {string} endpoint - API endpoint
 * @param {Object} data - Request body
 * @returns {Promise} Response data
 */
export const post = async (endpoint, data = {}) => {
  const response = await fetch(`${BASE_URL}${endpoint}`, {
    method: 'POST',
    headers: createHeaders(),
    body: JSON.stringify(data)
  });
  return handleResponse(response);
};

/**
 * Uploads file
 * @param {string} endpoint - API endpoint
 * @param {File} file - File to upload
 * @param {Object} metadata - Additional metadata
 * @returns {Promise} Response data
 */
export const uploadFile = async (endpoint, file, metadata = {}) => {
  const formData = new FormData();
  formData.append('file', file);
  Object.entries(metadata).forEach(([key, value]) => {
    formData.append(key, value);
  });
  const headers = {};
  const token = sessionStorage.getItem('authToken');
  if (token) {
    headers['Authorization'] = `Bearer ${token}`;
  }
  const response = await fetch(`${BASE_URL}${endpoint}`, {
    method: 'POST',
    headers,
    body: formData
  });
  return handleResponse(response);
};

export default { get, post, uploadFile };
```

---

## Part 2B: Schema Validation and RJSF Setup

### Task 2B.1: AJV Schema Validator Configuration

Create a centralized AJV validator instance with custom error messages support.

```javascript
// src/schemas/validator.js
import Ajv from 'ajv';
import ajvErrors from 'ajv-errors';
import addFormats from 'ajv-formats';

import personDefinitions from './person_definitions.json';
import formDataSchema from './form_data_schema.json';
import formObjectSchema from './form_object_schema.json';
import taskSchema from './task_schema.json';

/**
 * Create and configure AJV validator instance
 * @returns {Ajv} Configured AJV instance
 */
const createValidator = () => {
  const ajv = new Ajv({ 
    allErrors: true,
    verbose: true,
    strict: false,
    $data: true
  });
  
  // Add format validators (date, email, uri, etc.)
  addFormats(ajv);
  
  // Add custom error messages support
  ajvErrors(ajv);
  
  // Register all schema definitions
  ajv.addSchema(personDefinitions, 'person_definitions.json');
  ajv.addSchema(formDataSchema, 'form_data_schema.json');
  ajv.addSchema(formObjectSchema, 'form_object_schema.json');
  ajv.addSchema(taskSchema, 'task_schema.json');
  
  return ajv;
};

// Singleton validator instance
let validatorInstance = null;

/**
 * Get or create the AJV validator instance
 * @returns {Ajv} AJV validator instance
 */
export const getValidator = () => {
  if (!validatorInstance) {
    validatorInstance = createValidator();
  }
  return validatorInstance;
};

/**
 * Validate form data against person schema
 * @param {Object} formData - The form data to validate
 * @param {string} objectType - The object type discriminator
 * @returns {{ valid: boolean, errors: Array }} Validation result
 */
export const validatePersonData = (formData, objectType) => {
  const ajv = getValidator();
  const validate = ajv.getSchema('person_definitions.json#/$defs/personObject');
  
  const dataWithType = { ...formData, object_type: objectType };
  const valid = validate(dataWithType);
  
  return {
    valid,
    errors: valid ? [] : formatErrors(validate.errors)
  };
};

/**
 * Format AJV errors into user-friendly messages
 * @param {Array} errors - AJV error array
 * @returns {Array} Formatted error objects
 */
const formatErrors = (errors) => {
  if (!errors) return [];
  
  return errors.map(error => ({
    field: error.instancePath.replace(/^\//, '').replace(/\//g, '.'),
    message: error.message,
    keyword: error.keyword,
    params: error.params
  }));
};

export default { getValidator, validatePersonData };
```

### Task 2B.2: RJSF Custom Validator Wrapper

```javascript
// src/schemas/rjsfValidator.js
import { customizeValidator } from '@rjsf/validator-ajv8';
import Ajv from 'ajv';
import ajvErrors from 'ajv-errors';
import addFormats from 'ajv-formats';

import personDefinitions from './person_definitions.json';

/**
 * Create custom RJSF validator with schema references
 */
const createRJSFValidator = () => {
  const ajv = new Ajv({
    allErrors: true,
    verbose: true,
    strict: false
  });
  
  addFormats(ajv);
  ajvErrors(ajv);
  
  // Pre-load person definitions for $ref resolution
  ajv.addSchema(personDefinitions, 'person_definitions.json');
  
  return customizeValidator({ ajv });
};

export const rjsfValidator = createRJSFValidator();

export default rjsfValidator;
```

### Task 2B.3: DynamicGravityTemplate for RJSF

This template handles dynamic field ordering based on `ui:priority`.

```javascript
// src/components/rjsf/templates/DynamicGravityTemplate.jsx
import React from 'react';
import PropTypes from 'prop-types';

/**
 * DynamicGravityTemplate - RJSF ObjectFieldTemplate with priority-based ordering
 * Fields are sorted by ui:priority and rendered with Bootstrap-like grid classes
 */
const DynamicGravityTemplate = (props) => {
  const { properties, uiSchema, title, description } = props;

  // Filter out empty properties and sort by priority
  const sortedFields = [...properties]
    .filter(field => field.content)
    .sort((a, b) => {
      const priorityA = uiSchema?.[a.name]?.['ui:priority'] || 999;
      const priorityB = uiSchema?.[b.name]?.['ui:priority'] || 999;
      return priorityA - priorityB;
    });

  return (
    <div className="rjsf-dynamic-layout">
      {title && (
        <legend className="form-section-title border-bottom mb-4 pb-2">
          {title}
        </legend>
      )}
      {description && (
        <p className="form-section-description text-muted mb-3">
          {description}
        </p>
      )}
      <div className="row g-3">
        {sortedFields.map((field) => {
          const fieldUiSchema = uiSchema?.[field.name] || {};
          const classNames = fieldUiSchema['ui:classNames'] || 'col-12';
          
          return (
            <div key={field.name} className={`${classNames} mb-3`}>
              {field.content}
            </div>
          );
        })}
      </div>
    </div>
  );
};

DynamicGravityTemplate.propTypes = {
  properties: PropTypes.arrayOf(PropTypes.shape({
    name: PropTypes.string.isRequired,
    content: PropTypes.node
  })).isRequired,
  uiSchema: PropTypes.object,
  title: PropTypes.string,
  description: PropTypes.string
};

DynamicGravityTemplate.defaultProps = {
  uiSchema: {},
  title: null,
  description: null
};

export default DynamicGravityTemplate;
```

### Task 2B.4: RobustTemplate with Grouping Support

```javascript
// src/components/rjsf/templates/RobustTemplate.jsx
import React from 'react';
import PropTypes from 'prop-types';

/**
 * RobustTemplate - RJSF ObjectFieldTemplate with grouping and ordering
 * Supports ui:group, ui:groupOrder, and ui:fieldOrder for complex layouts
 */
const RobustTemplate = (props) => {
  const { properties, uiSchema, title, description } = props;

  // Group fields by ui:group and sort within groups
  const groups = properties.reduce((acc, field) => {
    const meta = uiSchema?.[field.name] || {};
    const groupName = meta['ui:group'] || 'default';
    
    if (!acc[groupName]) {
      acc[groupName] = { 
        order: meta['ui:groupOrder'] || 99, 
        title: meta['ui:groupTitle'] || null,
        fields: [] 
      };
    }
    
    acc[groupName].fields.push({ 
      ...field, 
      fieldOrder: meta['ui:fieldOrder'] || 99,
      classNames: meta['ui:classNames'] || 'col-12'
    });
    
    return acc;
  }, {});

  // Sort groups by order then sort fields within each group
  const sortedGroupNames = Object.keys(groups)
    .sort((a, b) => groups[a].order - groups[b].order);

  return (
    <div className="rjsf-robust-layout">
      {title && (
        <legend className="form-section-title border-bottom mb-4 pb-2">
          {title}
        </legend>
      )}
      {description && (
        <p className="form-section-description text-muted mb-3">
          {description}
        </p>
      )}
      
      {sortedGroupNames.map(groupName => {
        const group = groups[groupName];
        const sortedFields = group.fields
          .sort((a, b) => a.fieldOrder - b.fieldOrder);
        
        return (
          <div key={groupName} className="form-group-container mb-4">
            {group.title && groupName !== 'default' && (
              <h4 className="form-group-title mb-3">{group.title}</h4>
            )}
            <div className="row g-3">
              {sortedFields.map(field => (
                <div key={field.name} className={`${field.classNames} mb-3`}>
                  {field.content}
                </div>
              ))}
            </div>
          </div>
        );
      })}
    </div>
  );
};

RobustTemplate.propTypes = {
  properties: PropTypes.arrayOf(PropTypes.shape({
    name: PropTypes.string.isRequired,
    content: PropTypes.node
  })).isRequired,
  uiSchema: PropTypes.object,
  title: PropTypes.string,
  description: PropTypes.string
};

RobustTemplate.defaultProps = {
  uiSchema: {},
  title: null,
  description: null
};

export default RobustTemplate;
```

### Task 2B.5: Templates Index

```javascript
// src/components/rjsf/templates/index.js
export { default as DynamicGravityTemplate } from './DynamicGravityTemplate';
export { default as RobustTemplate } from './RobustTemplate';
```

---

## Part 2C: Custom RJSF Widgets

### Task 2C.1: Custom SSN Widget

```javascript
// src/components/rjsf/widgets/CustomSSNWidget.jsx
import React, { useState, useCallback } from 'react';
import PropTypes from 'prop-types';

/**
 * CustomSSNWidget - Masked SSN input with format ###-##-####
 */
const CustomSSNWidget = (props) => {
  const { id, value, required, disabled, readonly, onChange, onBlur } = props;
  const [displayValue, setDisplayValue] = useState(formatSSN(value || ''));
  const [isMasked, setIsMasked] = useState(true);

  /**
   * Format SSN with dashes
   */
  function formatSSN(val) {
    const digits = val.replace(/\D/g, '').slice(0, 9);
    if (digits.length <= 3) return digits;
    if (digits.length <= 5) return `${digits.slice(0, 3)}-${digits.slice(3)}`;
    return `${digits.slice(0, 3)}-${digits.slice(3, 5)}-${digits.slice(5)}`;
  }

  /**
   * Mask SSN for display (show last 4 only)
   */
  function maskSSN(val) {
    const digits = val.replace(/\D/g, '');
    if (digits.length < 9) return formatSSN(val);
    return `***-**-${digits.slice(5)}`;
  }

  const handleChange = useCallback((e) => {
    const formatted = formatSSN(e.target.value);
    setDisplayValue(formatted);
    onChange(formatted.replace(/-/g, ''));
  }, [onChange]);

  const handleBlur = useCallback((e) => {
    setIsMasked(true);
    if (onBlur) onBlur(id, e.target.value);
  }, [id, onBlur]);

  const handleFocus = useCallback(() => {
    setIsMasked(false);
    setDisplayValue(formatSSN(value || ''));
  }, [value]);

  return (
    <input
      id={id}
      type="text"
      className="form-control ssn-input"
      value={isMasked ? maskSSN(value || '') : displayValue}
      placeholder="###-##-####"
      maxLength={11}
      required={required}
      disabled={disabled}
      readOnly={readonly}
      onChange={handleChange}
      onBlur={handleBlur}
      onFocus={handleFocus}
      aria-label="Social Security Number"
    />
  );
};

CustomSSNWidget.propTypes = {
  id: PropTypes.string.isRequired,
  value: PropTypes.string,
  required: PropTypes.bool,
  disabled: PropTypes.bool,
  readonly: PropTypes.bool,
  onChange: PropTypes.func.isRequired,
  onBlur: PropTypes.func
};

export default CustomSSNWidget;
```

### Task 2C.2: Custom DOB Widget

```javascript
// src/components/rjsf/widgets/CustomDOBWidget.jsx
import React, { useState, useCallback } from 'react';
import PropTypes from 'prop-types';

/**
 * CustomDOBWidget - Date of Birth input with MM/DD/YYYY format
 */
const CustomDOBWidget = (props) => {
  const { id, value, required, disabled, readonly, onChange, onBlur } = props;
  const [displayValue, setDisplayValue] = useState(value || '');

  /**
   * Format date as MM/DD/YYYY
   */
  function formatDOB(val) {
    const digits = val.replace(/\D/g, '').slice(0, 8);
    if (digits.length <= 2) return digits;
    if (digits.length <= 4) return `${digits.slice(0, 2)}/${digits.slice(2)}`;
    return `${digits.slice(0, 2)}/${digits.slice(2, 4)}/${digits.slice(4)}`;
  }

  /**
   * Validate date is real and within range (1890 - today)
   */
  function isValidDOB(dateStr) {
    const parts = dateStr.split('/');
    if (parts.length !== 3) return false;
    
    const month = parseInt(parts[0], 10);
    const day = parseInt(parts[1], 10);
    const year = parseInt(parts[2], 10);
    
    if (month < 1 || month > 12) return false;
    if (day < 1 || day > 31) return false;
    if (year < 1890 || year > new Date().getFullYear()) return false;
    
    const date = new Date(year, month - 1, day);
    return date.getMonth() === month - 1 && date.getDate() === day;
  }

  const handleChange = useCallback((e) => {
    const formatted = formatDOB(e.target.value);
    setDisplayValue(formatted);
    onChange(formatted);
  }, [onChange]);

  const handleBlur = useCallback((e) => {
    if (onBlur) onBlur(id, e.target.value);
  }, [id, onBlur]);

  const isInvalid = displayValue.length === 10 && !isValidDOB(displayValue);

  return (
    <input
      id={id}
      type="text"
      className={`form-control dob-input ${isInvalid ? 'is-invalid' : ''}`}
      value={displayValue}
      placeholder="MM/DD/YYYY"
      maxLength={10}
      required={required}
      disabled={disabled}
      readOnly={readonly}
      onChange={handleChange}
      onBlur={handleBlur}
      aria-label="Date of Birth"
    />
  );
};

CustomDOBWidget.propTypes = {
  id: PropTypes.string.isRequired,
  value: PropTypes.string,
  required: PropTypes.bool,
  disabled: PropTypes.bool,
  readonly: PropTypes.bool,
  onChange: PropTypes.func.isRequired,
  onBlur: PropTypes.func
};

export default CustomDOBWidget;
```

### Task 2C.3: Custom Percent Widget

```javascript
// src/components/rjsf/widgets/CustomPercentWidget.jsx
import React, { useState, useCallback } from 'react';
import PropTypes from 'prop-types';

/**
 * CustomPercentWidget - Ownership percentage input (1-100%)
 */
const CustomPercentWidget = (props) => {
  const { id, value, required, disabled, readonly, onChange, onBlur } = props;
  const [displayValue, setDisplayValue] = useState(value || '');

  /**
   * Format as percentage with % symbol
   */
  function formatPercent(val) {
    const stripped = val.replace(/[^\d]/g, '');
    const num = parseInt(stripped, 10);
    if (isNaN(num)) return '';
    if (num > 100) return '100%';
    return `${num}%`;
  }

  const handleChange = useCallback((e) => {
    const rawValue = e.target.value.replace('%', '');
    const formatted = formatPercent(rawValue);
    setDisplayValue(formatted);
    onChange(formatted);
  }, [onChange]);

  const handleBlur = useCallback((e) => {
    if (onBlur) onBlur(id, e.target.value);
  }, [id, onBlur]);

  return (
    <input
      id={id}
      type="text"
      className="form-control percent-input"
      value={displayValue}
      placeholder="25%"
      maxLength={4}
      required={required}
      disabled={disabled}
      readOnly={readonly}
      onChange={handleChange}
      onBlur={handleBlur}
      aria-label="Ownership Percentage"
    />
  );
};

CustomPercentWidget.propTypes = {
  id: PropTypes.string.isRequired,
  value: PropTypes.string,
  required: PropTypes.bool,
  disabled: PropTypes.bool,
  readonly: PropTypes.bool,
  onChange: PropTypes.func.isRequired,
  onBlur: PropTypes.func
};

export default CustomPercentWidget;
```

### Task 2C.4: Widgets Index

```javascript
// src/components/rjsf/widgets/index.js
export { default as CustomSSNWidget } from './CustomSSNWidget';
export { default as CustomDOBWidget } from './CustomDOBWidget';
export { default as CustomPercentWidget } from './CustomPercentWidget';
```

---

## Part 2D: SchemaForm Component

### Task 2D.1: Main SchemaForm Component

```javascript
// src/components/rjsf/SchemaForm.jsx
import React, { useCallback, useMemo } from 'react';
import PropTypes from 'prop-types';
import Form from '@rjsf/core';

import rjsfValidator from '../../schemas/rjsfValidator';
import { DynamicGravityTemplate } from './templates';
import { CustomSSNWidget, CustomDOBWidget, CustomPercentWidget } from './widgets';

/**
 * SchemaForm - Wrapper around RJSF Form with pre-configured widgets and templates
 */
const SchemaForm = (props) => {
  const {
    schema,
    uiSchema,
    formData,
    onChange,
    onSubmit,
    onError,
    children,
    disabled,
    readonly,
    liveValidate,
    showErrorList,
    templateType
  } = props;

  // Register custom widgets
  const widgets = useMemo(() => ({
    ssnWidget: CustomSSNWidget,
    dobWidget: CustomDOBWidget,
    percentWidget: CustomPercentWidget
  }), []);

  // Select template based on type prop
  const templates = useMemo(() => ({
    ObjectFieldTemplate: DynamicGravityTemplate
  }), [templateType]);

  // Handle form change with debounce-friendly callback
  const handleChange = useCallback(({ formData: newData }) => {
    if (onChange) onChange(newData);
  }, [onChange]);

  // Handle form submission
  const handleSubmit = useCallback(({ formData: submittedData }) => {
    if (onSubmit) onSubmit(submittedData);
  }, [onSubmit]);

  // Handle validation errors
  const handleError = useCallback((errors) => {
    if (onError) onError(errors);
  }, [onError]);

  return (
    <Form
      schema={schema}
      uiSchema={uiSchema}
      formData={formData}
      validator={rjsfValidator}
      widgets={widgets}
      templates={templates}
      onChange={handleChange}
      onSubmit={handleSubmit}
      onError={handleError}
      disabled={disabled}
      readonly={readonly}
      liveValidate={liveValidate}
      showErrorList={showErrorList ? 'bottom' : false}
      noHtml5Validate
    >
      {children}
    </Form>
  );
};

SchemaForm.propTypes = {
  schema: PropTypes.object.isRequired,
  uiSchema: PropTypes.object,
  formData: PropTypes.object,
  onChange: PropTypes.func,
  onSubmit: PropTypes.func,
  onError: PropTypes.func,
  children: PropTypes.node,
  disabled: PropTypes.bool,
  readonly: PropTypes.bool,
  liveValidate: PropTypes.bool,
  showErrorList: PropTypes.bool,
  templateType: PropTypes.oneOf(['dynamic', 'robust'])
};

SchemaForm.defaultProps = {
  uiSchema: {},
  formData: {},
  onChange: null,
  onSubmit: null,
  onError: null,
  children: null,
  disabled: false,
  readonly: false,
  liveValidate: false,
  showErrorList: true,
  templateType: 'dynamic'
};

export default SchemaForm;
```

### Task 2D.2: RJSF Components Index

```javascript
// src/components/rjsf/index.js
export { default as SchemaForm } from './SchemaForm';
export * from './templates';
export * from './widgets';
```

---

## Part 2E: UI Schemas for Forms

### Task 2E.1: Entity Form UI Schema

```javascript
// src/schemas/uiSchemas/entityFormUiSchema.js

export const entityFormUiSchema = {
  'ui:order': [
    'name', 'title_at_entity', 'entity_name', 'entity_type', 'entity_address'
  ],
  name: {
    'ui:priority': 1,
    'ui:classNames': 'col-12',
    firstName: { 'ui:classNames': 'col-md-5 col-12', 'ui:placeholder': 'First Name' },
    middleName: { 'ui:classNames': 'col-md-2 col-12', 'ui:placeholder': 'MI' },
    lastName: { 'ui:classNames': 'col-md-5 col-12', 'ui:placeholder': 'Last Name' }
  },
  title_at_entity: {
    'ui:priority': 2,
    'ui:classNames': 'col-md-6 col-12',
    'ui:placeholder': 'Select your title'
  },
  entity_name: {
    'ui:priority': 3,
    'ui:classNames': 'col-md-6 col-12',
    'ui:placeholder': 'Legal entity name'
  },
  entity_type: {
    'ui:priority': 4,
    'ui:classNames': 'col-md-6 col-12',
    'ui:placeholder': 'Select entity type'
  },
  entity_address: {
    'ui:priority': 5,
    'ui:classNames': 'col-12',
    'ui:group': 'address',
    'ui:groupTitle': 'Entity Address',
    address1: { 'ui:classNames': 'col-md-6 col-12', 'ui:placeholder': 'Street Address' },
    address2: { 'ui:classNames': 'col-md-6 col-12', 'ui:placeholder': 'Suite/Unit (optional)' },
    city: { 'ui:classNames': 'col-md-4 col-12', 'ui:placeholder': 'City' },
    state: { 'ui:classNames': 'col-md-4 col-12', 'ui:placeholder': 'State' },
    zipCode: { 'ui:classNames': 'col-md-4 col-12', 'ui:placeholder': 'ZIP Code' }
  }
};

export default entityFormUiSchema;
```

### Task 2E.2: Control Individual UI Schema

```javascript
// src/schemas/uiSchemas/controlIndividualUiSchema.js

export const controlIndividualUiSchema = {
  'ui:order': [
    'name', 'title_at_entity', 'dob', 'address', 'citizenship', 'tin', 'govt_id'
  ],
  name: {
    'ui:priority': 1,
    'ui:classNames': 'col-12',
    firstName: { 'ui:classNames': 'col-md-5 col-12' },
    middleName: { 'ui:classNames': 'col-md-2 col-12' },
    lastName: { 'ui:classNames': 'col-md-5 col-12' }
  },
  title_at_entity: {
    'ui:priority': 2,
    'ui:classNames': 'col-md-6 col-12'
  },
  dob: {
    'ui:priority': 3,
    'ui:classNames': 'col-md-6 col-12',
    'ui:widget': 'dobWidget'
  },
  address: {
    'ui:priority': 4,
    'ui:classNames': 'col-12',
    'ui:group': 'address',
    'ui:groupTitle': 'Residential Address'
  },
  citizenship: {
    'ui:priority': 5,
    'ui:classNames': 'col-md-6 col-12',
    'ui:widget': 'radio',
    'ui:options': { inline: true }
  },
  tin: {
    'ui:priority': 6,
    'ui:classNames': 'col-md-6 col-12',
    value: { 'ui:widget': 'ssnWidget' }
  },
  govt_id: {
    'ui:priority': 6,
    'ui:classNames': 'col-md-6 col-12'
  }
};

export default controlIndividualUiSchema;
```

### Task 2E.3: Beneficial Owner UI Schema

```javascript
// src/schemas/uiSchemas/beneficialOwnerUiSchema.js

export const beneficialOwnerUiSchema = {
  'ui:order': [
    'owner_type', 'trust_name', 'entity_name', 'name', 'title_at_entity',
    'dob', 'ownership_percentage', 'address', 'citizenship', 'tin', 'govt_id'
  ],
  owner_type: {
    'ui:priority': 1,
    'ui:classNames': 'col-md-6 col-12',
    'ui:widget': 'radio'
  },
  trust_name: {
    'ui:priority': 2,
    'ui:classNames': 'col-md-6 col-12'
  },
  entity_name: {
    'ui:priority': 3,
    'ui:classNames': 'col-md-6 col-12'
  },
  name: {
    'ui:priority': 4,
    'ui:classNames': 'col-12',
    firstName: { 'ui:classNames': 'col-md-5 col-12' },
    middleName: { 'ui:classNames': 'col-md-2 col-12' },
    lastName: { 'ui:classNames': 'col-md-5 col-12' }
  },
  title_at_entity: {
    'ui:priority': 5,
    'ui:classNames': 'col-md-6 col-12'
  },
  dob: {
    'ui:priority': 6,
    'ui:classNames': 'col-md-6 col-12',
    'ui:widget': 'dobWidget'
  },
  ownership_percentage: {
    'ui:priority': 7,
    'ui:classNames': 'col-md-4 col-12',
    'ui:widget': 'percentWidget'
  },
  address: {
    'ui:priority': 8,
    'ui:classNames': 'col-12',
    'ui:group': 'address',
    'ui:groupTitle': 'Residential Address'
  },
  citizenship: {
    'ui:priority': 9,
    'ui:classNames': 'col-md-6 col-12',
    'ui:widget': 'radio',
    'ui:options': { inline: true }
  },
  tin: {
    'ui:priority': 10,
    'ui:classNames': 'col-md-6 col-12',
    value: { 'ui:widget': 'ssnWidget' }
  },
  govt_id: {
    'ui:priority': 10,
    'ui:classNames': 'col-md-6 col-12'
  }
};

export default beneficialOwnerUiSchema;
```

### Task 2E.4: UI Schemas Index

```javascript
// src/schemas/uiSchemas/index.js
export { default as entityFormUiSchema } from './entityFormUiSchema';
export { default as controlIndividualUiSchema } from './controlIndividualUiSchema';
export { default as beneficialOwnerUiSchema } from './beneficialOwnerUiSchema';
```

### Task 2E.5: Schemas Index

```javascript
// src/schemas/index.js
export { getValidator, validatePersonData } from './validator';
export { default as rjsfValidator } from './rjsfValidator';
export * from './uiSchemas';

// Re-export JSON schemas for direct access
export { default as personDefinitions } from './person_definitions.json';
export { default as formDataSchema } from './form_data_schema.json';
export { default as taskSchema } from './task_schema.json';
```

---

## Part 3: Redux Store Setup

### Task 3.1: Auth Slice

```javascript
// src/store/slices/authSlice.js
import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  isAuthenticated: false,
  user: null,
  token: null,
  loading: false,
  error: null,
  assignmentId: null
};

const authSlice = createSlice({
  name: 'auth',
  initialState,
  reducers: {
    loginRequest: (state) => {
      state.loading = true;
      state.error = null;
    },
    loginSuccess: (state, action) => {
      state.loading = false;
      state.isAuthenticated = true;
      state.user = action.payload.user;
      state.token = action.payload.token;
      state.assignmentId = action.payload.assignmentId;
      state.error = null;
    },
    loginFailure: (state, action) => {
      state.loading = false;
      state.error = action.payload;
    },
    logoutRequest: (state) => {
      state.loading = true;
    },
    logoutSuccess: () => initialState,
    clearAuthError: (state) => {
      state.error = null;
    }
  }
});

export const {
  loginRequest,
  loginSuccess,
  loginFailure,
  logoutRequest,
  logoutSuccess,
  clearAuthError
} = authSlice.actions;

export default authSlice.reducer;
```

### Task 3.2: Task Slice

```javascript
// src/store/slices/taskSlice.js
import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  tasks: [],
  currentTask: null,
  loading: false,
  error: null
};

const taskSlice = createSlice({
  name: 'task',
  initialState,
  reducers: {
    fetchTasksRequest: (state) => {
      state.loading = true;
      state.error = null;
    },
    fetchTasksSuccess: (state, action) => {
      state.loading = false;
      state.tasks = action.payload;
    },
    fetchTasksFailure: (state, action) => {
      state.loading = false;
      state.error = action.payload;
    },
    setCurrentTask: (state, action) => {
      state.currentTask = action.payload;
    },
    updateTaskStatus: (state, action) => {
      const { taskId, status } = action.payload;
      const task = state.tasks.find((t) => t.id === taskId);
      if (task) {
        task.status = status;
      }
    },
    clearTasks: () => initialState
  }
});

export const {
  fetchTasksRequest,
  fetchTasksSuccess,
  fetchTasksFailure,
  setCurrentTask,
  updateTaskStatus,
  clearTasks
} = taskSlice.actions;

export default taskSlice.reducer;
```

### Task 3.3: Form Slice (Schema-Driven)

```javascript
// src/store/slices/formSlice.js
import { createSlice } from '@reduxjs/toolkit';

/**
 * Form slice for schema-driven forms with RJSF
 * Stores form data keyed by formId for multi-form support
 */
const initialState = {
  forms: {},              // Keyed by formId: { data, errors, isDirty, isValid }
  beneficialOwners: [],   // Array of beneficial owner form data
  boCount: 0,
  loading: false,
  error: null,
  submitSuccess: false,
  validationErrors: {}    // Keyed by formId
};

const formSlice = createSlice({
  name: 'form',
  initialState,
  reducers: {
    // Initialize a form with default data
    initializeForm: (state, action) => {
      const { formId, initialData = {} } = action.payload;
      if (!state.forms[formId]) {
        state.forms[formId] = {
          data: initialData,
          errors: [],
          isDirty: false,
          isValid: false,
          lastUpdated: Date.now()
        };
      }
    },
    
    // Update form data (called on RJSF onChange)
    updateFormData: (state, action) => {
      const { formId, data } = action.payload;
      if (!state.forms[formId]) {
        state.forms[formId] = { data: {}, errors: [], isDirty: false };
      }
      state.forms[formId].data = data;
      state.forms[formId].isDirty = true;
      state.forms[formId].lastUpdated = Date.now();
    },
    
    // Set validation errors from AJV/RJSF
    setFormErrors: (state, action) => {
      const { formId, errors } = action.payload;
      if (state.forms[formId]) {
        state.forms[formId].errors = errors;
        state.forms[formId].isValid = errors.length === 0;
      }
      state.validationErrors[formId] = errors;
    },
    
    // Copy data between forms (e.g., "I am the control individual")
    copyFormData: (state, action) => {
      const { sourceFormId, targetFormId, fields } = action.payload;
      const sourceData = state.forms[sourceFormId]?.data || {};
      
      if (!state.forms[targetFormId]) {
        state.forms[targetFormId] = { data: {}, errors: [], isDirty: false };
      }
      
      // Copy specified fields or all data
      if (fields && Array.isArray(fields)) {
        fields.forEach(field => {
          if (sourceData[field] !== undefined) {
            state.forms[targetFormId].data[field] = sourceData[field];
          }
        });
      } else {
        state.forms[targetFormId].data = { ...sourceData };
      }
      state.forms[targetFormId].isDirty = true;
    },
    
    // Reset a specific form
    resetForm: (state, action) => {
      const { formId, initialData = {} } = action.payload;
      state.forms[formId] = {
        data: initialData,
        errors: [],
        isDirty: false,
        isValid: false,
        lastUpdated: Date.now()
      };
    },
    
    // Fetch form data from API
    fetchFormDataRequest: (state) => {
      state.loading = true;
      state.error = null;
    },
    fetchFormDataSuccess: (state, action) => {
      const { formId, data } = action.payload;
      state.loading = false;
      if (formId) {
        state.forms[formId] = {
          data,
          errors: [],
          isDirty: false,
          isValid: true,
          lastUpdated: Date.now()
        };
      }
    },
    fetchFormDataFailure: (state, action) => {
      state.loading = false;
      state.error = action.payload;
    },
    
    // Submit form data
    submitFormRequest: (state) => {
      state.loading = true;
      state.error = null;
      state.submitSuccess = false;
    },
    submitFormSuccess: (state, action) => {
      state.loading = false;
      state.submitSuccess = true;
      const { formId } = action.payload || {};
      if (formId && state.forms[formId]) {
        state.forms[formId].isDirty = false;
      }
    },
    submitFormFailure: (state, action) => {
      state.loading = false;
      state.error = action.payload;
      state.submitSuccess = false;
    },
    
    // Beneficial owner management
    addBeneficialOwner: (state, action) => {
      state.beneficialOwners.push(action.payload);
      state.boCount = state.beneficialOwners.length;
    },
    updateBeneficialOwner: (state, action) => {
      const { index, data } = action.payload;
      if (state.beneficialOwners[index]) {
        state.beneficialOwners[index] = data;
      }
    },
    removeBeneficialOwner: (state, action) => {
      state.beneficialOwners.splice(action.payload, 1);
      state.boCount = state.beneficialOwners.length;
    },
    
    clearFormState: () => initialState,
    resetSubmitStatus: (state) => {
      state.submitSuccess = false;
      state.error = null;
    }
  }
});

export const {
  initializeForm,
  updateFormData,
  setFormErrors,
  copyFormData,
  resetForm,
  fetchFormDataRequest,
  fetchFormDataSuccess,
  fetchFormDataFailure,
  submitFormRequest,
  submitFormSuccess,
  submitFormFailure,
  addBeneficialOwner,
  updateBeneficialOwner,
  removeBeneficialOwner,
  clearFormState,
  resetSubmitStatus
} = formSlice.actions;

// Selectors
export const selectForms = (state) => state.form.forms;
export const selectFormData = (formId) => (state) => 
  state.form.forms[formId]?.data || {};
export const selectFormErrors = (formId) => (state) => 
  state.form.forms[formId]?.errors || [];
export const selectIsFormDirty = (formId) => (state) => 
  state.form.forms[formId]?.isDirty || false;
export const selectIsFormValid = (formId) => (state) => 
  state.form.forms[formId]?.isValid || false;
export const selectBeneficialOwners = (state) => state.form.beneficialOwners;
export const selectBOCount = (state) => state.form.boCount;
export const selectFormLoading = (state) => state.form.loading;
export const selectFormError = (state) => state.form.error;
export const selectSubmitSuccess = (state) => state.form.submitSuccess;

export default formSlice.reducer;
```

### Task 3.4: Upload Slice

```javascript
// src/store/slices/uploadSlice.js
import { createSlice } from '@reduxjs/toolkit';

const initialState = {
  uploadedFiles: [],
  requiredDocs: [],
  uploading: false,
  loading: false,
  error: null,
  uploadSuccess: false,
  currentFile: null
};

const uploadSlice = createSlice({
  name: 'upload',
  initialState,
  reducers: {
    fetchUploadedFilesRequest: (state) => {
      state.loading = true;
      state.error = null;
    },
    fetchUploadedFilesSuccess: (state, action) => {
      state.loading = false;
      state.uploadedFiles = action.payload.files || [];
      state.requiredDocs = action.payload.requiredDocs || [];
    },
    fetchUploadedFilesFailure: (state, action) => {
      state.loading = false;
      state.error = action.payload;
    },
    uploadFileRequest: (state, action) => {
      state.uploading = true;
      state.error = null;
      state.uploadSuccess = false;
      state.currentFile = action.payload?.fileName || null;
    },
    uploadFileSuccess: (state, action) => {
      state.uploading = false;
      state.uploadSuccess = true;
      state.uploadedFiles.push(action.payload);
      state.currentFile = null;
    },
    uploadFileFailure: (state, action) => {
      state.uploading = false;
      state.error = action.payload;
      state.uploadSuccess = false;
      state.currentFile = null;
    },
    removeUploadedFile: (state, action) => {
      state.uploadedFiles = state.uploadedFiles.filter(
        (file) => file.id !== action.payload
      );
    },
    resetUploadStatus: (state) => {
      state.uploadSuccess = false;
      state.error = null;
    },
    clearUploadState: () => initialState
  }
});

export const {
  fetchUploadedFilesRequest,
  fetchUploadedFilesSuccess,
  fetchUploadedFilesFailure,
  uploadFileRequest,
  uploadFileSuccess,
  uploadFileFailure,
  removeUploadedFile,
  resetUploadStatus,
  clearUploadState
} = uploadSlice.actions;

export default uploadSlice.reducer;
```

### Task 3.5: Store Configuration

```javascript
// src/store/index.js
import { configureStore } from '@reduxjs/toolkit';
import createSagaMiddleware from 'redux-saga';
import authReducer from './slices/authSlice';
import taskReducer from './slices/taskSlice';
import formReducer from './slices/formSlice';
import uploadReducer from './slices/uploadSlice';
import { uiFieldsReducer } from 'ui-lib';
import rootSaga from './sagas/rootSaga';

const sagaMiddleware = createSagaMiddleware();

const store = configureStore({
  reducer: {
    auth: authReducer,
    task: taskReducer,
    form: formReducer,
    upload: uploadReducer,
    ui: {
      fields: uiFieldsReducer
    }
  },
  middleware: (getDefaultMiddleware) =>
    getDefaultMiddleware({ thunk: false }).concat(sagaMiddleware)
});

sagaMiddleware.run(rootSaga);

export default store;
```

### Task 3.6: Selectors

```javascript
// src/store/selectors/index.js
import { createSelector } from '@reduxjs/toolkit';

// Auth selectors
export const selectAuth = (state) => state.auth;
export const selectIsAuthenticated = (state) => state.auth.isAuthenticated;
export const selectAuthLoading = (state) => state.auth.loading;
export const selectAuthError = (state) => state.auth.error;
export const selectAssignmentId = (state) => state.auth.assignmentId;
export const selectUser = (state) => state.auth.user;

// Task selectors
export const selectTaskState = (state) => state.task;
export const selectAllTasks = (state) => state.task.tasks;
export const selectCurrentTask = (state) => state.task.currentTask;
export const selectTaskLoading = (state) => state.task.loading;

export const selectTodoTasks = createSelector(
  selectAllTasks,
  (tasks) => tasks.filter((t) => t.status === 'todo' || t.status === 'in_progress')
);

export const selectDoneTasks = createSelector(
  selectAllTasks,
  (tasks) => tasks.filter((t) => t.status === 'done')
);

// Form selectors
export const selectFormState = (state) => state.form;
export const selectFormData = (state) => state.form.formData;
export const selectFormLoading = (state) => state.form.loading;
export const selectFormError = (state) => state.form.error;
export const selectFormSubmitSuccess = (state) => state.form.submitSuccess;
export const selectBeneficialOwners = (state) => state.form.beneficialOwners;
export const selectBOCount = (state) => state.form.boCount;

// Upload selectors
export const selectUploadState = (state) => state.upload;
export const selectUploadedFiles = (state) => state.upload.uploadedFiles;
export const selectRequiredDocs = (state) => state.upload.requiredDocs;
export const selectUploading = (state) => state.upload.uploading;
export const selectUploadSuccess = (state) => state.upload.uploadSuccess;
```

---

## Part 4: Redux Sagas

### Task 4.1: Auth Saga

```javascript
// src/store/sagas/authSaga.js
import { call, put, takeLatest } from 'redux-saga/effects';
import { post } from '@utils/apiClient';
import { API_ENDPOINTS, ROUTES } from '@utils/constants';
import {
  loginRequest,
  loginSuccess,
  loginFailure,
  logoutRequest,
  logoutSuccess
} from '../slices/authSlice';

/**
 * Handles login API call
 * @param {Object} action - Redux action with payload
 */
function* loginSaga(action) {
  try {
    const { userId, password } = action.payload;
    const response = yield call(post, API_ENDPOINTS.LOGIN, { userId, password });
    
    sessionStorage.setItem('authToken', response.token);
    sessionStorage.setItem('assignmentId', response.assignmentId);
    
    yield put(loginSuccess({
      user: response.user,
      token: response.token,
      assignmentId: response.assignmentId
    }));
    
    // Navigation handled by component
  } catch (error) {
    yield put(loginFailure(error.message || 'Login failed'));
  }
}

/**
 * Handles logout API call
 * @param {Object} action - Redux action with payload
 */
function* logoutSaga(action) {
  try {
    const { assignmentId } = action.payload || {};
    if (assignmentId) {
      yield call(post, API_ENDPOINTS.LOGOUT, { assignmentId });
    }
    
    sessionStorage.removeItem('authToken');
    sessionStorage.removeItem('assignmentId');
    
    yield put(logoutSuccess());
  } catch (error) {
    // Still logout on error
    sessionStorage.clear();
    yield put(logoutSuccess());
  }
}

export function* authSagaWatcher() {
  yield takeLatest(loginRequest.type, loginSaga);
  yield takeLatest(logoutRequest.type, logoutSaga);
}

export default authSagaWatcher;
```

### Task 4.2: Form Saga

```javascript
// src/store/sagas/formSaga.js
import { call, put, takeLatest, select } from 'redux-saga/effects';
import { get, post } from '@utils/apiClient';
import {
  fetchFormDataRequest,
  fetchFormDataSuccess,
  fetchFormDataFailure,
  submitFormRequest,
  submitFormSuccess,
  submitFormFailure
} from '../slices/formSlice';
import { selectAssignmentId } from '../selectors';

/**
 * Generic GET form data saga
 * @param {Object} action - Action with apiAddress, successCallback, failureCallback
 */
function* getFormDataSaga(action) {
  try {
    const { apiAddress, successCallback, failureCallback } = action.payload;
    const assignmentId = yield select(selectAssignmentId);
    
    const response = yield call(get, apiAddress, { assignmentId });
    
    yield put(fetchFormDataSuccess(response));
    
    if (successCallback && typeof successCallback === 'function') {
      successCallback(response);
    }
  } catch (error) {
    yield put(fetchFormDataFailure(error.message));
    
    const { failureCallback } = action.payload || {};
    if (failureCallback && typeof failureCallback === 'function') {
      failureCallback(error);
    } else {
      // Route to error page for unhandled errors
      window.location.href = '/error';
    }
  }
}

/**
 * Generic POST form data saga
 * @param {Object} action - Action with apiAddress, payload, callbacks
 */
function* postFormDataSaga(action) {
  try {
    const { 
      apiAddress, 
      payload, 
      successCallback, 
      failureCallback 
    } = action.payload;
    
    const assignmentId = yield select(selectAssignmentId);
    const requestPayload = { ...payload, assignmentId };
    
    const response = yield call(post, apiAddress, requestPayload);
    
    yield put(submitFormSuccess(response));
    
    if (successCallback && typeof successCallback === 'function') {
      successCallback(response);
    }
  } catch (error) {
    yield put(submitFormFailure(error.message));
    
    const { failureCallback } = action.payload || {};
    if (failureCallback && typeof failureCallback === 'function') {
      failureCallback(error);
    } else {
      window.location.href = '/error';
    }
  }
}

export function* formSagaWatcher() {
  yield takeLatest(fetchFormDataRequest.type, getFormDataSaga);
  yield takeLatest(submitFormRequest.type, postFormDataSaga);
}

export default formSagaWatcher;
```

### Task 4.3: Task Saga

```javascript
// src/store/sagas/taskSaga.js
import { call, put, takeLatest, select } from 'redux-saga/effects';
import { get } from '@utils/apiClient';
import { API_ENDPOINTS } from '@utils/constants';
import {
  fetchTasksRequest,
  fetchTasksSuccess,
  fetchTasksFailure
} from '../slices/taskSlice';
import { selectAssignmentId } from '../selectors';

/**
 * Fetches task details for assignment
 * @param {Object} action - Action with assignmentId and callbacks
 */
function* getTaskDetailsSaga(action) {
  try {
    const { 
      apiAddress, 
      assignmentId, 
      successCallback, 
      failureCallback 
    } = action.payload || {};
    
    const storedAssignmentId = yield select(selectAssignmentId);
    const id = assignmentId || storedAssignmentId;
    
    const endpoint = apiAddress || API_ENDPOINTS.GET_TASKS;
    const response = yield call(get, endpoint, { assignmentId: id });
    
    yield put(fetchTasksSuccess(response.tasks || response));
    
    if (successCallback && typeof successCallback === 'function') {
      successCallback(response);
    }
  } catch (error) {
    yield put(fetchTasksFailure(error.message));
    
    const { failureCallback } = action.payload || {};
    if (failureCallback && typeof failureCallback === 'function') {
      failureCallback(error);
    } else {
      window.location.href = '/error';
    }
  }
}

export function* taskSagaWatcher() {
  yield takeLatest(fetchTasksRequest.type, getTaskDetailsSaga);
}

export default taskSagaWatcher;
```

### Task 4.4: Upload Saga

```javascript
// src/store/sagas/uploadSaga.js
import { call, put, takeLatest, select } from 'redux-saga/effects';
import { get, uploadFile as uploadFileApi } from '@utils/apiClient';
import { API_ENDPOINTS } from '@utils/constants';
import {
  fetchUploadedFilesRequest,
  fetchUploadedFilesSuccess,
  fetchUploadedFilesFailure,
  uploadFileRequest,
  uploadFileSuccess,
  uploadFileFailure
} from '../slices/uploadSlice';
import { selectAssignmentId, selectCurrentTask } from '../selectors';

/**
 * Fetches uploaded files info
 * @param {Object} action - Action with assignmentId, taskId, callbacks
 */
function* getUploadedFilesSaga(action) {
  try {
    const { 
      apiAddress, 
      assignmentId, 
      taskId, 
      successCallback, 
      failureCallback 
    } = action.payload || {};
    
    const storedAssignmentId = yield select(selectAssignmentId);
    const currentTask = yield select(selectCurrentTask);
    
    const id = assignmentId || storedAssignmentId;
    const tId = taskId || currentTask?.id;
    
    const endpoint = apiAddress || API_ENDPOINTS.GET_UPLOADED_FILES;
    const response = yield call(get, endpoint, { assignmentId: id, taskId: tId });
    
    yield put(fetchUploadedFilesSuccess(response));
    
    if (successCallback) successCallback(response);
  } catch (error) {
    yield put(fetchUploadedFilesFailure(error.message));
    
    const { failureCallback } = action.payload || {};
    if (failureCallback) {
      failureCallback(error);
    } else {
      window.location.href = '/error';
    }
  }
}

/**
 * Uploads a file
 * @param {Object} action - Action with file, assignmentId, taskId, callbacks
 */
function* uploadFileSaga(action) {
  try {
    const { 
      apiAddress, 
      assignmentId, 
      taskId, 
      file, 
      successCallback, 
      failureCallback 
    } = action.payload;
    
    const storedAssignmentId = yield select(selectAssignmentId);
    const currentTask = yield select(selectCurrentTask);
    
    const id = assignmentId || storedAssignmentId;
    const tId = taskId || currentTask?.id;
    
    const endpoint = apiAddress || API_ENDPOINTS.UPLOAD_FILE;
    const metadata = { assignmentId: id, taskId: tId };
    
    const response = yield call(uploadFileApi, endpoint, file, metadata);
    
    yield put(uploadFileSuccess(response));
    
    if (successCallback) successCallback(response);
  } catch (error) {
    yield put(uploadFileFailure(error.message));
    
    const { failureCallback } = action.payload || {};
    if (failureCallback) {
      failureCallback(error);
    } else {
      window.location.href = '/error';
    }
  }
}

export function* uploadSagaWatcher() {
  yield takeLatest(fetchUploadedFilesRequest.type, getUploadedFilesSaga);
  yield takeLatest(uploadFileRequest.type, uploadFileSaga);
}

export default uploadSagaWatcher;
```

### Task 4.5: Root Saga

```javascript
// src/store/sagas/rootSaga.js
import { all, fork } from 'redux-saga/effects';
import authSagaWatcher from './authSaga';
import formSagaWatcher from './formSaga';
import taskSagaWatcher from './taskSaga';
import uploadSagaWatcher from './uploadSaga';

/**
 * Root saga that combines all saga watchers
 */
export default function* rootSaga() {
  yield all([
    fork(authSagaWatcher),
    fork(formSagaWatcher),
    fork(taskSagaWatcher),
    fork(uploadSagaWatcher)
  ]);
}
```

---

## Part 5: Common Components

### Task 5.1: PageContainer Component

```javascript
// src/components/common/PageContainer/PageContainer.jsx
import React from 'react';
import { connect } from 'react-redux';
import PropTypes from 'prop-types';
import './PageContainer.scss';

/**
 * Container component that wraps pages with redux connection
 * @param {Object} props - Component props
 */
const PageContainer = ({ 
  children, 
  className, 
  loading,
  ...restProps 
}) => {
  if (loading) {
    return (
      <div className="page-container page-container--loading">
        <div className="page-container__loader">Loading...</div>
      </div>
    );
  }

  return (
    <div className={`page-container ${className || ''}`.trim()} {...restProps}>
      {children}
    </div>
  );
};

PageContainer.propTypes = {
  children: PropTypes.node.isRequired,
  className: PropTypes.string,
  loading: PropTypes.bool
};

PageContainer.defaultProps = {
  className: '',
  loading: false
};

/**
 * Creates connected PageContainer with custom mapState and mapDispatch
 * @param {Function} mapStateToProps - State mapper
 * @param {Object} mapDispatchToProps - Action mapper
 */
export const createPageContainer = (mapStateToProps, mapDispatchToProps) => {
  return connect(mapStateToProps, mapDispatchToProps)(PageContainer);
};

export default PageContainer;
```

### Task 5.2: RouterContainer Component

```javascript
// src/components/common/RouterContainer/RouterContainer.jsx
import React from 'react';
import { connect } from 'react-redux';
import { useNavigate, useLocation } from 'react-router-dom';
import PropTypes from 'prop-types';

/**
 * Container that provides routing capabilities with redux connection
 * @param {Object} props - Component props
 */
const RouterContainer = ({ 
  children, 
  isAuthenticated,
  ...restProps 
}) => {
  const navigate = useNavigate();
  const location = useLocation();

  const routerProps = {
    navigate,
    location,
    isAuthenticated,
    ...restProps
  };

  return (
    <>
      {React.Children.map(children, (child) => {
        if (React.isValidElement(child)) {
          return React.cloneElement(child, routerProps);
        }
        return child;
      })}
    </>
  );
};

RouterContainer.propTypes = {
  children: PropTypes.node.isRequired,
  isAuthenticated: PropTypes.bool
};

const mapStateToProps = (state) => ({
  isAuthenticated: state.auth.isAuthenticated,
  user: state.auth.user,
  assignmentId: state.auth.assignmentId
});

/**
 * Creates connected RouterContainer with custom mapState and mapDispatch
 * @param {Function} customMapState - Additional state mapper
 * @param {Object} customMapDispatch - Additional action mapper
 */
export const createRouterContainer = (customMapState, customMapDispatch) => {
  const mergedMapState = (state) => ({
    ...mapStateToProps(state),
    ...(customMapState ? customMapState(state) : {})
  });
  return connect(mergedMapState, customMapDispatch)(RouterContainer);
};

export default connect(mapStateToProps)(RouterContainer);
```

### Task 5.3: PageLayout Component

```javascript
// src/components/common/PageLayout/PageLayout.jsx
import React from 'react';
import PropTypes from 'prop-types';
import HeaderComponent from '../HeaderComponent/HeaderComponent';
import FooterComponent from '../FooterComponent/FooterComponent';
import './PageLayout.scss';

/**
 * Main page layout with header, body (top, middle, bottom), and footer
 * @param {Object} props - Component props
 */
const PageLayout = ({
  headerConfig,
  footerConfig,
  showHeader,
  showFooter,
  children,
  className
}) => {
  return (
    <div className={`page-layout ${className || ''}`.trim()}>
      {showHeader && (
        <header className="page-layout__header">
          <HeaderComponent {...headerConfig} />
        </header>
      )}
      
      <main className="page-layout__body">
        {children}
      </main>
      
      {showFooter && (
        <footer className="page-layout__footer">
          <FooterComponent {...footerConfig} />
        </footer>
      )}
    </div>
  );
};

PageLayout.propTypes = {
  headerConfig: PropTypes.shape({
    logo: PropTypes.node,
    title: PropTypes.string,
    navLinks: PropTypes.array,
    showHamburger: PropTypes.oneOfType([PropTypes.bool, PropTypes.string])
  }),
  footerConfig: PropTypes.shape({
    links: PropTypes.array,
    copyright: PropTypes.string
  }),
  showHeader: PropTypes.bool,
  showFooter: PropTypes.bool,
  children: PropTypes.node.isRequired,
  className: PropTypes.string
};

PageLayout.defaultProps = {
  headerConfig: {},
  footerConfig: {},
  showHeader: true,
  showFooter: true,
  className: ''
};

export default PageLayout;
```

```scss
// src/components/common/PageLayout/PageLayout.scss
.page-layout {
  display: flex;
  flex-direction: column;
  min-height: 100vh;

  &__header {
    flex-shrink: 0;
  }

  &__body {
    flex: 1;
    display: flex;
    flex-direction: column;
  }

  &__footer {
    flex-shrink: 0;
    margin-top: auto;
  }
}
```

### Task 5.4: HeaderComponent

```javascript
// src/components/common/HeaderComponent/HeaderComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { useNavigate } from 'react-router-dom';
import { Header } from 'ui-lib';
import { ROUTES } from '@utils/constants';
import './HeaderComponent.scss';

/**
 * Application header component
 * @param {Object} props - Component props
 */
const HeaderComponent = ({
  logo,
  title,
  navLinks,
  showHamburger,
  showLogout,
  onLogout
}) => {
  const navigate = useNavigate();

  const defaultLogo = (
    <img src="/assets/logo.svg" alt="Company Logo" className="header-logo" />
  );

  const handleLogout = () => {
    if (onLogout) {
      onLogout();
    }
    navigate(ROUTES.LOGOUT);
  };

  const rightContent = showLogout ? (
    <button 
      type="button" 
      className="header__logout-btn"
      onClick={handleLogout}
    >
      Sign Out
    </button>
  ) : null;

  return (
    <Header
      logo={logo || defaultLogo}
      title={title || 'Entity Verification'}
      navLinks={navLinks || []}
      showHamburger={showHamburger}
      rightContent={rightContent}
      sticky
    />
  );
};

HeaderComponent.propTypes = {
  logo: PropTypes.node,
  title: PropTypes.string,
  navLinks: PropTypes.arrayOf(PropTypes.shape({
    label: PropTypes.string.isRequired,
    href: PropTypes.string.isRequired,
    active: PropTypes.bool
  })),
  showHamburger: PropTypes.oneOfType([PropTypes.bool, PropTypes.string]),
  showLogout: PropTypes.bool,
  onLogout: PropTypes.func
};

HeaderComponent.defaultProps = {
  showHamburger: 'auto',
  showLogout: true
};

export default HeaderComponent;
```

### Task 5.5: FooterComponent

```javascript
// src/components/common/FooterComponent/FooterComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Footer } from 'ui-lib';
import './FooterComponent.scss';

/**
 * Application footer component
 * @param {Object} props - Component props
 */
const FooterComponent = ({
  links,
  copyright,
  showLinks
}) => {
  const defaultLinks = [
    { label: 'Privacy Policy', href: '/privacy' },
    { label: 'Terms of Service', href: '/terms' },
    { label: 'Contact Us', href: '/contact' }
  ];

  const currentYear = new Date().getFullYear();
  const defaultCopyright = `© ${currentYear} Entity Verification. All rights reserved.`;

  const footerColumns = showLinks ? [
    {
      title: 'Legal',
      links: links || defaultLinks
    }
  ] : [];

  return (
    <Footer
      columns={footerColumns}
      copyright={copyright || defaultCopyright}
    />
  );
};

FooterComponent.propTypes = {
  links: PropTypes.arrayOf(PropTypes.shape({
    label: PropTypes.string.isRequired,
    href: PropTypes.string.isRequired,
    external: PropTypes.bool
  })),
  copyright: PropTypes.string,
  showLinks: PropTypes.bool
};

FooterComponent.defaultProps = {
  showLinks: true
};

export default FooterComponent;
```

### Task 5.6: PageBody Component

```javascript
// src/components/common/PageBody/PageBody.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Heading } from 'ui-lib';
import './PageBody.scss';

/**
 * Page body component with configurable header and body content
 * @param {Object} props - Component props
 */
const PageBody = ({
  headerConfig,
  children,
  className
}) => {
  const { title, subtitle, description } = headerConfig || {};

  return (
    <div className={`page-body ${className || ''}`.trim()}>
      {headerConfig && (title || subtitle) && (
        <div className="page-body__header">
          {title && (
            <Heading level={1} className="page-body__title">
              {title}
            </Heading>
          )}
          {subtitle && (
            <Heading level={2} visualLevel={4} className="page-body__subtitle">
              {subtitle}
            </Heading>
          )}
          {description && (
            <p className="page-body__description">{description}</p>
          )}
        </div>
      )}
      
      <div className="page-body__content">
        {children}
      </div>
    </div>
  );
};

PageBody.propTypes = {
  headerConfig: PropTypes.shape({
    title: PropTypes.string,
    subtitle: PropTypes.string,
    description: PropTypes.string
  }),
  children: PropTypes.node.isRequired,
  className: PropTypes.string
};

PageBody.defaultProps = {
  headerConfig: null,
  className: ''
};

export default PageBody;
```

```scss
// src/components/common/PageBody/PageBody.scss
.page-body {
  display: flex;
  flex-direction: column;
  flex: 1;
  max-width: 1200px;
  margin: 0 auto;
  padding: var(--spacing-4);
  width: 100%;

  @media (min-width: 768px) {
    padding: var(--spacing-6);
  }

  &__header {
    margin-bottom: var(--spacing-6);
    padding-bottom: var(--spacing-4);
    border-bottom: 1px solid var(--color-border);
  }

  &__title {
    margin-bottom: var(--spacing-2);
  }

  &__subtitle {
    color: var(--color-gray-600);
    font-weight: var(--font-weight-normal);
  }

  &__description {
    margin-top: var(--spacing-3);
    color: var(--color-gray-700);
  }

  &__content {
    flex: 1;
  }
}
```

### Task 5.7: FormContainer Component

```javascript
// src/components/common/FormContainer/FormContainer.jsx
import React, { createContext, useContext, useCallback } from 'react';
import PropTypes from 'prop-types';
import { Form } from 'ui-lib';
import './FormContainer.scss';

const FormContainerContext = createContext(null);

/**
 * Hook to access form container context
 */
export const useFormContainer = () => {
  const context = useContext(FormContainerContext);
  if (!context) {
    throw new Error('useFormContainer must be used within FormContainer');
  }
  return context;
};

/**
 * Form container with context and provider
 * @param {Object} props - Component props
 */
const FormContainer = ({
  id,
  name,
  action,
  onSubmit,
  onValidate,
  initialValues,
  children,
  className
}) => {
  const handleSubmit = useCallback((values) => {
    if (onValidate) {
      const errors = onValidate(values);
      const hasErrors = Object.values(errors).some(
        (fieldErrors) => fieldErrors && fieldErrors.length > 0
      );
      if (hasErrors) {
        return;
      }
    }
    if (onSubmit) {
      onSubmit(values);
    }
  }, [onSubmit, onValidate]);

  const contextValue = {
    formId: id,
    formName: name,
    formAction: action
  };

  return (
    <FormContainerContext.Provider value={contextValue}>
      <div className={`form-container ${className || ''}`.trim()}>
        <Form
          formId={id}
          name={name}
          action={action}
          onSubmit={handleSubmit}
          validate={onValidate}
          initialValues={initialValues}
        >
          {children}
        </Form>
      </div>
    </FormContainerContext.Provider>
  );
};

FormContainer.propTypes = {
  id: PropTypes.string.isRequired,
  name: PropTypes.string,
  action: PropTypes.string,
  onSubmit: PropTypes.func,
  onValidate: PropTypes.func,
  initialValues: PropTypes.object,
  children: PropTypes.node.isRequired,
  className: PropTypes.string
};

FormContainer.defaultProps = {
  name: '',
  action: '',
  initialValues: {},
  className: ''
};

export default FormContainer;
```

### Task 5.8: FormButtons Component

```javascript
// src/components/common/FormButtons/FormButtons.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Button, GroupContainer } from 'ui-lib';
import './FormButtons.scss';

/**
 * Form buttons component with Submit and Cancel
 * @param {Object} props - Component props
 */
const FormButtons = ({
  submitLabel,
  cancelLabel,
  onCancel,
  loading,
  disabled,
  showCancel,
  className
}) => {
  return (
    <div className={`form-buttons ${className || ''}`.trim()}>
      <GroupContainer 
        direction="row" 
        gap="md" 
        justify="end"
        wrap
      >
        {showCancel && (
          <Button
            type="button"
            variant="outline-secondary"
            onClick={onCancel}
            disabled={loading}
          >
            {cancelLabel}
          </Button>
        )}
        <Button
          type="submit"
          variant="primary"
          loading={loading}
          disabled={disabled || loading}
        >
          {submitLabel}
        </Button>
      </GroupContainer>
    </div>
  );
};

FormButtons.propTypes = {
  submitLabel: PropTypes.string,
  cancelLabel: PropTypes.string,
  onCancel: PropTypes.func,
  loading: PropTypes.bool,
  disabled: PropTypes.bool,
  showCancel: PropTypes.bool,
  className: PropTypes.string
};

FormButtons.defaultProps = {
  submitLabel: 'Next',
  cancelLabel: 'Cancel',
  loading: false,
  disabled: false,
  showCancel: true,
  className: ''
};

export default FormButtons;
```

---

## Part 6: Form Field Components

### Task 6.1: FullNameComponent

```javascript
// src/components/forms/FullNameComponent/FullNameComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { 
  Input, 
  Fieldset, 
  Legend, 
  GroupContainer 
} from 'ui-lib';
import { useResponsive } from 'ui-lib';
import { VALIDATION_RULES } from '@utils/constants';
import './FullNameComponent.scss';

/**
 * Full name component with first, middle, and last name fields
 * @param {Object} props - Component props
 */
const FullNameComponent = ({
  legend,
  fieldIdPrefix,
  showMiddle,
  onChange,
  className
}) => {
  const { isMobile } = useResponsive();
  const direction = isMobile ? 'column' : 'row';
  const { FIRST_NAME, MIDDLE_NAME, LAST_NAME } = VALIDATION_RULES;

  const handleFieldChange = (field, value) => {
    if (onChange) {
      onChange(field, value);
    }
  };

  return (
    <Fieldset className={`full-name-component ${className || ''}`.trim()}>
      {legend && <Legend>{legend}</Legend>}
      
      <GroupContainer direction={direction} gap="md">
        <div className="full-name-component__field">
          <Input
            fieldId={`${fieldIdPrefix}FirstName`}
            label="First Name"
            required
            minLength={FIRST_NAME.min}
            maxLength={FIRST_NAME.max}
            placeholder="First name"
            onChange={(e) => handleFieldChange('firstName', e.target.value)}
          />
        </div>

        {showMiddle && (
          <div className="full-name-component__field full-name-component__field--middle">
            <Input
              fieldId={`${fieldIdPrefix}MiddleName`}
              label="Middle Initial"
              minLength={MIDDLE_NAME.min}
              maxLength={MIDDLE_NAME.max}
              placeholder="M"
              onChange={(e) => handleFieldChange('middleName', e.target.value)}
            />
          </div>
        )}

        <div className="full-name-component__field">
          <Input
            fieldId={`${fieldIdPrefix}LastName`}
            label="Last Name"
            required
            minLength={LAST_NAME.min}
            maxLength={LAST_NAME.max}
            placeholder="Last name"
            onChange={(e) => handleFieldChange('lastName', e.target.value)}
          />
        </div>
      </GroupContainer>
    </Fieldset>
  );
};

FullNameComponent.propTypes = {
  legend: PropTypes.string,
  fieldIdPrefix: PropTypes.string,
  showMiddle: PropTypes.bool,
  onChange: PropTypes.func,
  className: PropTypes.string
};

FullNameComponent.defaultProps = {
  fieldIdPrefix: 'name',
  showMiddle: true,
  className: ''
};

export default FullNameComponent;
```

```scss
// src/components/forms/FullNameComponent/FullNameComponent.scss
.full-name-component {
  &__field {
    flex: 1;
    min-width: 0;

    &--middle {
      flex: 0 0 80px;
      max-width: 80px;

      @media (max-width: 767px) {
        flex: 1;
        max-width: 100%;
      }
    }
  }
}
```

### Task 6.2: AddressComponent

```javascript
// src/components/forms/AddressComponent/AddressComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { 
  Input, 
  Select, 
  Option, 
  Fieldset, 
  Legend, 
  GroupContainer,
  useResponsive 
} from 'ui-lib';
import { US_STATES, VALIDATION_RULES } from '@utils/constants';
import { VALIDATION_RULES as RULES } from '@utils/constants';
import './AddressComponent.scss';

/**
 * Address component with address lines, city, state, and zipcode
 * @param {Object} props - Component props
 */
const AddressComponent = ({
  legend,
  fieldIdPrefix,
  showAddress2,
  onChange,
  className
}) => {
  const { isMobile, isTablet } = useResponsive();
  const isSmallScreen = isMobile || isTablet;
  const { ADDRESS_LINE, CITY, ZIPCODE } = VALIDATION_RULES;

  const handleFieldChange = (field, value) => {
    if (onChange) {
      onChange(field, value);
    }
  };

  return (
    <Fieldset className={`address-component ${className || ''}`.trim()}>
      {legend && <Legend>{legend}</Legend>}
      
      <div className="address-component__form">
        <div className="address-component__row address-component__row--full">
          <Input
            fieldId={`${fieldIdPrefix}Address1`}
            label="Address Line 1"
            required
            minLength={ADDRESS_LINE.min}
            maxLength={ADDRESS_LINE.max}
            placeholder="Street address"
            onChange={(e) => handleFieldChange('address1', e.target.value)}
          />
        </div>

        {showAddress2 && (
          <div className="address-component__row address-component__row--full">
            <Input
              fieldId={`${fieldIdPrefix}Address2`}
              label="Address Line 2"
              minLength={ADDRESS_LINE.min}
              maxLength={ADDRESS_LINE.max}
              placeholder="Apt, suite, unit, etc. (optional)"
              onChange={(e) => handleFieldChange('address2', e.target.value)}
            />
          </div>
        )}

        <GroupContainer 
          direction={isSmallScreen ? 'column' : 'row'} 
          gap="md"
          className="address-component__row"
        >
          <div className="address-component__field address-component__field--city">
            <Input
              fieldId={`${fieldIdPrefix}City`}
              label="City"
              required
              minLength={CITY.min}
              maxLength={CITY.max}
              placeholder="City"
              onChange={(e) => handleFieldChange('city', e.target.value)}
            />
          </div>

          <div className="address-component__field address-component__field--state">
            <Select
              fieldId={`${fieldIdPrefix}State`}
              label="State"
              required
              onChange={(e) => handleFieldChange('state', e.target.value)}
            >
              <Option value="">Select State</Option>
              {Object.entries(US_STATES).map(([code, name]) => (
                <Option key={code} value={code}>{name}</Option>
              ))}
            </Select>
          </div>

          <div className="address-component__field address-component__field--zip">
            <Input
              fieldId={`${fieldIdPrefix}Zipcode`}
              label="ZIP Code"
              required
              minLength={ZIPCODE.min}
              maxLength={ZIPCODE.max}
              placeholder="12345"
              onChange={(e) => handleFieldChange('zipcode', e.target.value)}
            />
          </div>
        </GroupContainer>
      </div>
    </Fieldset>
  );
};

AddressComponent.propTypes = {
  legend: PropTypes.string,
  fieldIdPrefix: PropTypes.string,
  showAddress2: PropTypes.bool,
  onChange: PropTypes.func,
  className: PropTypes.string
};

AddressComponent.defaultProps = {
  fieldIdPrefix: 'address',
  showAddress2: true,
  className: ''
};

export default AddressComponent;
```

```scss
// src/components/forms/AddressComponent/AddressComponent.scss
.address-component {
  &__form {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-4);
  }

  &__row {
    width: 100%;

    &--full {
      max-width: 100%;
    }
  }

  &__field {
    flex: 1;
    min-width: 0;

    &--city {
      flex: 2;
    }

    &--state {
      flex: 2;
    }

    &--zip {
      flex: 1;
      min-width: 120px;
    }
  }
}
```

### Task 6.3: TitleComponent

```javascript
// src/components/forms/TitleComponent/TitleComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Select, Option, Fieldset, Legend } from 'ui-lib';
import { ENTITY_TITLES } from '@utils/enums';
import './TitleComponent.scss';

/**
 * Title component for selecting individual's title at entity
 * @param {Object} props - Component props
 */
const TitleComponent = ({
  legend,
  fieldId,
  required,
  onChange,
  className
}) => {
  return (
    <Fieldset className={`title-component ${className || ''}`.trim()}>
      {legend && <Legend>{legend}</Legend>}
      
      <Select
        fieldId={fieldId}
        label="Title"
        required={required}
        onChange={(e) => onChange && onChange(e.target.value)}
      >
        <Option value="">Select your title</Option>
        {Object.entries(ENTITY_TITLES).map(([key, label]) => (
          <Option key={key} value={key}>{label}</Option>
        ))}
      </Select>
    </Fieldset>
  );
};

TitleComponent.propTypes = {
  legend: PropTypes.string,
  fieldId: PropTypes.string,
  required: PropTypes.bool,
  onChange: PropTypes.func,
  className: PropTypes.string
};

TitleComponent.defaultProps = {
  legend: 'What is your title at Entity?',
  fieldId: 'entityTitle',
  required: true,
  className: ''
};

export default TitleComponent;
```

### Task 6.4: EntityTypeComponent

```javascript
// src/components/forms/EntityTypeComponent/EntityTypeComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Select, Option, Fieldset, Legend } from 'ui-lib';
import { ENTITY_TYPES } from '@utils/enums';
import './EntityTypeComponent.scss';

/**
 * Entity type component for selecting type of entity
 * @param {Object} props - Component props
 */
const EntityTypeComponent = ({
  legend,
  fieldId,
  required,
  onChange,
  className
}) => {
  return (
    <Fieldset className={`entity-type-component ${className || ''}`.trim()}>
      {legend && <Legend>{legend}</Legend>}
      
      <Select
        fieldId={fieldId}
        label="Entity Type"
        required={required}
        onChange={(e) => onChange && onChange(e.target.value)}
      >
        <Option value="">Select entity type</Option>
        {Object.entries(ENTITY_TYPES).map(([key, label]) => (
          <Option key={key} value={key}>{label}</Option>
        ))}
      </Select>
    </Fieldset>
  );
};

EntityTypeComponent.propTypes = {
  legend: PropTypes.string,
  fieldId: PropTypes.string,
  required: PropTypes.bool,
  onChange: PropTypes.func,
  className: PropTypes.string
};

EntityTypeComponent.defaultProps = {
  legend: 'What is the type of Entity?',
  fieldId: 'entityType',
  required: true,
  className: ''
};

export default EntityTypeComponent;
```

### Task 6.5: IdentityComponent

```javascript
// src/components/forms/IdentityComponent/IdentityComponent.jsx
import React, { useState } from 'react';
import PropTypes from 'prop-types';
import { RadioGroup, Radio, Fieldset, Legend } from 'ui-lib';
import { IDENTITY_OPTIONS } from '@utils/enums';
import SSNComponent from '../SSNComponent/SSNComponent';
import EINComponent from '../EINComponent/EINComponent';
import OtherGovtIDComponent from '../OtherGovtIDComponent/OtherGovtIDComponent';
import './IdentityComponent.scss';

/**
 * Identity component with radio options and conditional ID inputs
 * @param {Object} props - Component props
 */
const IdentityComponent = ({
  legend,
  fieldIdPrefix,
  onChange,
  className
}) => {
  const [selectedOption, setSelectedOption] = useState('');

  const handleOptionChange = (value) => {
    setSelectedOption(value);
    if (onChange) {
      onChange('identityType', value);
    }
  };

  const handleIdChange = (idType, value) => {
    if (onChange) {
      onChange(idType, value);
    }
  };

  return (
    <div className={`identity-component ${className || ''}`.trim()}>
      <Fieldset>
        <Legend>{legend || 'Do you have US issued ID?'}</Legend>
        
        <RadioGroup
          fieldId={`${fieldIdPrefix}IdentityType`}
          onChange={handleOptionChange}
        >
          {Object.entries(IDENTITY_OPTIONS).map(([key, label]) => (
            <Radio key={key} value={key}>{label}</Radio>
          ))}
        </RadioGroup>
      </Fieldset>

      {selectedOption === 'SSN' && (
        <SSNComponent
          legend="Provide SSN details"
          fieldId={`${fieldIdPrefix}SSN`}
          onChange={(value) => handleIdChange('ssn', value)}
        />
      )}

      {selectedOption === 'EIN' && (
        <EINComponent
          legend="Provide EIN details"
          fieldId={`${fieldIdPrefix}EIN`}
          onChange={(value) => handleIdChange('ein', value)}
        />
      )}

      {selectedOption === 'OTHER' && (
        <OtherGovtIDComponent
          fieldIdPrefix={`${fieldIdPrefix}GovtId`}
          onChange={handleIdChange}
        />
      )}
    </div>
  );
};

IdentityComponent.propTypes = {
  legend: PropTypes.string,
  fieldIdPrefix: PropTypes.string,
  onChange: PropTypes.func,
  className: PropTypes.string
};

IdentityComponent.defaultProps = {
  legend: 'Do you have US issued ID?',
  fieldIdPrefix: 'identity',
  className: ''
};

export default IdentityComponent;
```

### Task 6.6: SSNComponent

```javascript
// src/components/forms/SSNComponent/SSNComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { SSNInput, Fieldset, Legend } from 'ui-lib';
import { VALIDATION_RULES } from '@utils/constants';
import './SSNComponent.scss';

/**
 * SSN component with built-in validation from UI lib
 * @param {Object} props - Component props
 */
const SSNComponent = ({
  legend,
  fieldId,
  masked,
  required,
  onChange,
  className
}) => {
  const { SSN } = VALIDATION_RULES;

  return (
    <Fieldset className={`ssn-component ${className || ''}`.trim()}>
      {legend && <Legend>{legend}</Legend>}
      
      <SSNInput
        fieldId={fieldId}
        label="Social Security Number (SSN)"
        required={required}
        masked={masked}
        minLength={SSN.min}
        maxLength={SSN.max}
        helpText="Format: XXX-XX-XXXX"
        onChange={(value) => onChange && onChange(value)}
      />
    </Fieldset>
  );
};

SSNComponent.propTypes = {
  legend: PropTypes.string,
  fieldId: PropTypes.string,
  masked: PropTypes.bool,
  required: PropTypes.bool,
  onChange: PropTypes.func,
  className: PropTypes.string
};

SSNComponent.defaultProps = {
  legend: 'Provide SSN details',
  fieldId: 'ssn',
  masked: true,
  required: true,
  className: ''
};

export default SSNComponent;
```

### Task 6.7: EINComponent

```javascript
// src/components/forms/EINComponent/EINComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { EINInput, Fieldset, Legend } from 'ui-lib';
import { VALIDATION_RULES } from '@utils/constants';
import './EINComponent.scss';

/**
 * EIN component with built-in validation from UI lib
 * @param {Object} props - Component props
 */
const EINComponent = ({
  legend,
  fieldId,
  required,
  onChange,
  className
}) => {
  const { EIN } = VALIDATION_RULES;

  return (
    <Fieldset className={`ein-component ${className || ''}`.trim()}>
      {legend && <Legend>{legend}</Legend>}
      
      <EINInput
        fieldId={fieldId}
        label="Employer Identification Number (EIN)"
        required={required}
        minLength={EIN.min}
        maxLength={EIN.max}
        helpText="Format: XX-XXXXXXX"
        onChange={(value) => onChange && onChange(value)}
      />
    </Fieldset>
  );
};

EINComponent.propTypes = {
  legend: PropTypes.string,
  fieldId: PropTypes.string,
  required: PropTypes.bool,
  onChange: PropTypes.func,
  className: PropTypes.string
};

EINComponent.defaultProps = {
  legend: 'Provide EIN details',
  fieldId: 'ein',
  required: true,
  className: ''
};

export default EINComponent;
```

### Task 6.8: OtherGovtIDComponent

```javascript
// src/components/forms/OtherGovtIDComponent/OtherGovtIDComponent.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { 
  Input, 
  Select, 
  Option, 
  Fieldset, 
  Legend, 
  GroupContainer 
} from 'ui-lib';
import { COUNTRIES, VALIDATION_RULES } from '@utils/constants';
import './OtherGovtIDComponent.scss';

/**
 * Other Government ID component for non-US issued IDs
 * @param {Object} props - Component props
 */
const OtherGovtIDComponent = ({
  fieldIdPrefix,
  onChange,
  className
}) => {
  const { GOVT_ID } = VALIDATION_RULES;

  const handleFieldChange = (field, value) => {
    if (onChange) {
      onChange(field, value);
    }
  };

  return (
    <div className={`other-govt-id-component ${className || ''}`.trim()}>
      <Fieldset>
        <Legend>Provide Govt issued ID details</Legend>
        
        <Input
          fieldId={`${fieldIdPrefix}Number`}
          label="Government ID Number"
          required
          minLength={GOVT_ID.min}
          maxLength={GOVT_ID.max}
          placeholder="Enter your government-issued ID"
          onChange={(e) => handleFieldChange('govtIdNumber', e.target.value)}
        />
      </Fieldset>

      <Fieldset>
        <Legend>Country of issuance</Legend>
        
        <Select
          fieldId={`${fieldIdPrefix}Country`}
          label="Country"
          required
          onChange={(e) => handleFieldChange('govtIdCountry', e.target.value)}
        >
          <Option value="">Select country</Option>
          {Object.entries(COUNTRIES).map(([code, name]) => (
            <Option key={code} value={code}>{name}</Option>
          ))}
        </Select>
      </Fieldset>
    </div>
  );
};

OtherGovtIDComponent.propTypes = {
  fieldIdPrefix: PropTypes.string,
  onChange: PropTypes.func,
  className: PropTypes.string
};

OtherGovtIDComponent.defaultProps = {
  fieldIdPrefix: 'govtId',
  className: ''
};

export default OtherGovtIDComponent;
```

---

*Continue to Part 7: Entity and Control Forms...*

---

## Part 7: Entity and Control Forms (Schema-Driven)

### Task 7.1: EntityAndIndividualForm with RJSF

```javascript
// src/components/forms/EntityAndIndividualForm/EntityAndIndividualForm.jsx
import React, { useCallback, useMemo } from 'react';
import PropTypes from 'prop-types';
import { useDispatch, useSelector } from 'react-redux';

import { SchemaForm } from '@components/rjsf';
import FormContainer from '@components/common/FormContainer/FormContainer';
import FormButtons from '@components/common/FormButtons/FormButtons';

import personDefinitions from '@schemas/person_definitions.json';
import { entityFormUiSchema } from '@schemas/uiSchemas';
import { selectFormData, updateFormData } from '@store/slices/formSlice';
import { FORM_IDS } from '@utils/constants';

import './EntityAndIndividualForm.scss';

/**
 * Entity and Individual form using react-jsonschema-form
 * Schema-driven form with dynamic validation based on object_type
 */
const EntityAndIndividualForm = ({
  onSubmit,
  onCancel,
  isLoading,
  className
}) => {
  const dispatch = useDispatch();
  const formId = FORM_IDS.ENTITY_AND_INDIVIDUAL;
  
  // Get form data from Redux store
  const formData = useSelector(selectFormData(formId)) || {};

  // Build schema with object_type constraint for this form
  const formSchema = useMemo(() => ({
    ...personDefinitions.$defs.personObject,
    properties: {
      ...personDefinitions.$defs.personObject.properties,
      object_type: { const: 'individual_and_legal_entity' }
    }
  }), []);

  // Handle form data changes - sync to Redux
  const handleChange = useCallback((newData) => {
    dispatch(updateFormData({
      formId,
      data: { ...newData, object_type: 'individual_and_legal_entity' }
    }));
  }, [dispatch, formId]);

  // Handle form submission
  const handleSubmit = useCallback((submittedData) => {
    if (onSubmit) {
      onSubmit({
        ...submittedData,
        object_type: 'individual_and_legal_entity'
      });
    }
  }, [onSubmit]);

  // Handle validation errors
  const handleError = useCallback((errors) => {
    console.error('Form validation errors:', errors);
  }, []);

  return (
    <FormContainer
      formId={formId}
      className={`entity-individual-form ${className || ''}`.trim()}
    >
      <h2 className="entity-individual-form__title">
        Entity &amp; Individual Information
      </h2>
      
      <SchemaForm
        schema={formSchema}
        uiSchema={entityFormUiSchema}
        formData={formData}
        onChange={handleChange}
        onSubmit={handleSubmit}
        onError={handleError}
        disabled={isLoading}
        liveValidate={false}
        showErrorList
      >
        <FormButtons
          submitLabel="Continue"
          cancelLabel="Cancel"
          onCancel={onCancel}
          isSubmitting={isLoading}
          showCancel={!!onCancel}
        />
      </SchemaForm>
    </FormContainer>
  );
};

EntityAndIndividualForm.propTypes = {
  onSubmit: PropTypes.func.isRequired,
  onCancel: PropTypes.func,
  isLoading: PropTypes.bool,
  className: PropTypes.string
};

EntityAndIndividualForm.defaultProps = {
  onCancel: null,
  isLoading: false,
  className: ''
};

export default EntityAndIndividualForm;
```

```scss
// src/components/forms/EntityAndIndividualForm/EntityAndIndividualForm.scss
.entity-individual-form {
  &__section {
    margin-bottom: var(--spacing-8);
    padding-bottom: var(--spacing-6);
    border-bottom: 1px solid var(--color-border-light);

    &:last-of-type {
      border-bottom: none;
    }
  }

  &__section-title {
    font-size: var(--font-size-lg);
    font-weight: var(--font-weight-semibold);
    color: var(--color-text-primary);
    margin-bottom: var(--spacing-4);
  }
}
```

### Task 7.2: ControlIndividualForm with RJSF

```javascript
// src/components/forms/ControlIndividualForm/ControlIndividualForm.jsx
import React, { useState, useCallback, useMemo } from 'react';
import PropTypes from 'prop-types';
import { useSelector, useDispatch } from 'react-redux';
import { Checkbox, Alert } from 'ui-lib';

import { SchemaForm } from '@components/rjsf';
import FormContainer from '@components/common/FormContainer/FormContainer';
import FormButtons from '@components/common/FormButtons/FormButtons';

import personDefinitions from '@schemas/person_definitions.json';
import { controlIndividualUiSchema } from '@schemas/uiSchemas';
import { 
  selectFormData, 
  updateFormData, 
  copyFormData 
} from '@store/slices/formSlice';
import { FORM_IDS } from '@utils/constants';

import './ControlIndividualForm.scss';

/**
 * Control Individual Form using react-jsonschema-form
 * Supports "I am the control individual" checkbox to copy data
 */
const ControlIndividualForm = ({
  onSubmit,
  onCancel,
  isLoading,
  className
}) => {
  const dispatch = useDispatch();
  const formId = FORM_IDS.CONTROL_INDIVIDUAL;
  
  // State for self-declaration checkbox
  const [isControlSelf, setIsControlSelf] = useState(false);
  
  // Get form data from Redux
  const formData = useSelector(selectFormData(formId)) || {};
  const entityFormData = useSelector(
    selectFormData(FORM_IDS.ENTITY_AND_INDIVIDUAL)
  );

  // Build schema with control_individual constraint
  const formSchema = useMemo(() => ({
    ...personDefinitions.$defs.personObject,
    properties: {
      ...personDefinitions.$defs.personObject.properties,
      object_type: { const: 'control_individual' }
    }
  }), []);

  // Handle self-declaration checkbox change
  const handleControlSelfChange = useCallback((checked) => {
    setIsControlSelf(checked);
    if (checked && entityFormData) {
      // Copy relevant fields from entity form
      dispatch(copyFormData({
        sourceFormId: FORM_IDS.ENTITY_AND_INDIVIDUAL,
        targetFormId: formId,
        fields: ['name', 'title_at_entity', 'address']
      }));
    }
  }, [dispatch, entityFormData, formId]);

  // Handle form data changes
  const handleChange = useCallback((newData) => {
    dispatch(updateFormData({
      formId,
      data: { ...newData, object_type: 'control_individual' }
    }));
  }, [dispatch, formId]);

  // Handle form submission
  const handleSubmit = useCallback((submittedData) => {
    if (onSubmit) {
      onSubmit({
        ...submittedData,
        object_type: 'control_individual',
        isControlSelf
      });
    }
  }, [onSubmit, isControlSelf]);

  return (
    <FormContainer
      formId={formId}
      className={`control-individual-form ${className || ''}`.trim()}
    >
      <h2 className="control-individual-form__title">
        Control Individual Information
      </h2>

      {/* Self-declaration checkbox */}
      <div className="control-individual-form__self-check mb-4">
        <Checkbox
          fieldId="isControlSelf"
          label="I am the Control Individual for this entity"
          checked={isControlSelf}
          onChange={(e) => handleControlSelfChange(e.target.checked)}
        />
        
        {isControlSelf && (
          <Alert variant="info" className="mt-2">
            Your information from the previous step will be used.
          </Alert>
        )}
      </div>

      {/* Schema-driven form - disabled if self-declared */}
      <SchemaForm
        schema={formSchema}
        uiSchema={controlIndividualUiSchema}
        formData={formData}
        onChange={handleChange}
        onSubmit={handleSubmit}
        disabled={isLoading || isControlSelf}
        readonly={isControlSelf}
        liveValidate={false}
        showErrorList
      >
        <FormButtons
          submitLabel="Continue"
          cancelLabel="Back"
          onCancel={onCancel}
          isSubmitting={isLoading}
          showCancel={!!onCancel}
        />
      </SchemaForm>
    </FormContainer>
  );
};

ControlIndividualForm.propTypes = {
  onSubmit: PropTypes.func.isRequired,
  onCancel: PropTypes.func,
  isLoading: PropTypes.bool,
  className: PropTypes.string
};

ControlIndividualForm.defaultProps = {
  onCancel: null,
  isLoading: false,
  className: ''
};

export default ControlIndividualForm;
```

```scss
// src/components/forms/ControlIndividualForm/ControlIndividualForm.scss
.control-individual-form {
  &__section {
    margin-bottom: var(--spacing-8);
    padding-bottom: var(--spacing-6);
    border-bottom: 1px solid var(--color-border-light);

    &:last-of-type {
      border-bottom: none;
    }
  }

  &__section-title {
    font-size: var(--font-size-lg);
    font-weight: var(--font-weight-semibold);
    color: var(--color-text-primary);
    margin-bottom: var(--spacing-4);
  }

  &__info {
    margin-top: var(--spacing-4);
  }
}
```

### Task 7.3: BeneficialOwnerForm with RJSF

```javascript
// src/components/forms/BeneficialOwnerForm/BeneficialOwnerForm.jsx
import React, { useState, useCallback, useMemo } from 'react';
import PropTypes from 'prop-types';
import { useDispatch, useSelector } from 'react-redux';
import { RadioGroup, Radio, Alert, Fieldset, Legend } from 'ui-lib';

import { SchemaForm } from '@components/rjsf';
import FormContainer from '@components/common/FormContainer/FormContainer';
import FormButtons from '@components/common/FormButtons/FormButtons';

import personDefinitions from '@schemas/person_definitions.json';
import { beneficialOwnerUiSchema } from '@schemas/uiSchemas';
import { selectFormData, updateFormData } from '@store/slices/formSlice';
import { FORM_IDS } from '@utils/constants';
import { BENEFICIAL_OWNER_OPTIONS } from '@utils/enums';

import './BeneficialOwnerForm.scss';

/**
 * Beneficial Owner Form using react-jsonschema-form
 * Supports multiple owner types: SELF, OTHERS, NONE
 */
const BeneficialOwnerForm = ({
  ownerIndex,
  totalOwners,
  onSubmit,
  onCancel,
  onAddMore,
  isLoading,
  className
}) => {
  const dispatch = useDispatch();
  const formId = `${FORM_IDS.BENEFICIAL_OWNER}_${ownerIndex}`;
  
  // State for owner type selection
  const [ownerType, setOwnerType] = useState('');
  
  // Get form data from Redux
  const formData = useSelector(selectFormData(formId)) || {};

  // Build schema with beneficial_owner constraint and owner_type handling
  const formSchema = useMemo(() => {
    const baseSchema = personDefinitions.$defs.personObject;
    return {
      ...baseSchema,
      properties: {
        ...baseSchema.properties,
        object_type: { const: 'beneficial_owner' }
      }
    };
  }, []);

  // Dynamic UI schema based on owner type selection
  const dynamicUiSchema = useMemo(() => {
    if (ownerType === 'SELF') {
      // Hide most fields, only show ownership percentage
      return {
        ...beneficialOwnerUiSchema,
        name: { 'ui:widget': 'hidden' },
        address: { 'ui:widget': 'hidden' },
        dob: { 'ui:widget': 'hidden' },
        citizenship: { 'ui:widget': 'hidden' },
        tin: { 'ui:widget': 'hidden' },
        govt_id: { 'ui:widget': 'hidden' }
      };
    }
    return beneficialOwnerUiSchema;
  }, [ownerType]);

  // Handle owner type selection
  const handleOwnerTypeChange = useCallback((value) => {
    setOwnerType(value);
  }, []);

  // Handle form data changes
  const handleChange = useCallback((newData) => {
    dispatch(updateFormData({
      formId,
      data: { ...newData, object_type: 'beneficial_owner' }
    }));
  }, [dispatch, formId]);

  // Handle form submission
  const handleSubmit = useCallback((submittedData) => {
    if (onSubmit) {
      onSubmit({
        ...submittedData,
        object_type: 'beneficial_owner',
        ownerIndex,
        selectionType: ownerType
      });
    }
  }, [onSubmit, ownerIndex, ownerType]);

  // Can add more owners (max 4)
  const canAddMore = totalOwners < 4 && ownerType === 'OTHERS';

  return (
    <FormContainer
      formId={formId}
      className={`beneficial-owner-form ${className || ''}`.trim()}
    >
      <h2 className="beneficial-owner-form__title">
        Beneficial Owner {ownerIndex > 0 ? ownerIndex + 1 : ''} Information
      </h2>

      {/* Owner Type Selection - Only show on first owner */}
      {ownerIndex === 0 && (
        <div className="beneficial-owner-form__type-selection mb-4">
          <Fieldset>
            <Legend>Who are the Beneficial Owners?</Legend>
            <RadioGroup
              fieldId="beneficialOwnerType"
              onChange={handleOwnerTypeChange}
            >
              {Object.entries(BENEFICIAL_OWNER_OPTIONS).map(([key, label]) => (
                <Radio key={key} value={key}>{label}</Radio>
              ))}
            </RadioGroup>
          </Fieldset>
        </div>
      )}

      {/* SELF: Use previous data */}
      {ownerType === 'SELF' && (
        <Alert variant="info" className="mb-4">
          Your information from previous steps will be used. 
          Please enter your ownership percentage below.
        </Alert>
      )}

      {/* NONE: No beneficial owners required */}
      {ownerType === 'NONE' && (
        <Alert variant="info" className="mb-4">
          Since this is a Trust or Non-Profit, no Beneficial Owner 
          information is required.
        </Alert>
      )}

      {/* Show schema form for OTHERS or subsequent owners */}
      {(ownerType === 'OTHERS' || ownerType === 'SELF' || ownerIndex > 0) && (
        <SchemaForm
          schema={formSchema}
          uiSchema={dynamicUiSchema}
          formData={formData}
          onChange={handleChange}
          onSubmit={handleSubmit}
          disabled={isLoading}
          liveValidate={false}
          showErrorList
        >
          <div className="beneficial-owner-form__actions">
            {canAddMore && (
              <button
                type="button"
                className="btn btn-outline-primary me-3"
                onClick={onAddMore}
              >
                + Add Another Beneficial Owner
              </button>
            )}
            <FormButtons
              submitLabel="Continue"
              cancelLabel="Back"
              onCancel={onCancel}
              isSubmitting={isLoading}
              showCancel={!!onCancel}
            />
          </div>
        </SchemaForm>
      )}

      {/* For NONE type, just show navigation */}
      {ownerType === 'NONE' && (
        <FormButtons
          submitLabel="Continue"
          cancelLabel="Back"
          onCancel={onCancel}
          isSubmitting={isLoading}
          showCancel={!!onCancel}
          onSubmit={() => onSubmit({ selectionType: 'NONE' })}
        />
      )}
    </FormContainer>
  );
};

BeneficialOwnerForm.propTypes = {
  ownerIndex: PropTypes.number,
  totalOwners: PropTypes.number,
  onSubmit: PropTypes.func.isRequired,
  onCancel: PropTypes.func,
  onAddMore: PropTypes.func,
  isLoading: PropTypes.bool,
  className: PropTypes.string
};

BeneficialOwnerForm.defaultProps = {
  ownerIndex: 0,
  totalOwners: 1,
  onCancel: null,
  onAddMore: null,
  isLoading: false,
  className: ''
};

export default BeneficialOwnerForm;
```

```scss
// src/components/forms/BeneficialOwnerForm/BeneficialOwnerForm.scss
.beneficial-owner-form {
  &__section {
    margin-bottom: var(--spacing-8);
    padding-bottom: var(--spacing-6);
    border-bottom: 1px solid var(--color-border-light);

    &:last-of-type {
      border-bottom: none;
    }
  }

  &__section-title {
    font-size: var(--font-size-lg);
    font-weight: var(--font-weight-semibold);
    color: var(--color-text-primary);
    margin-bottom: var(--spacing-4);
  }

  &__actions {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-4);
  }

  &__add-btn {
    align-self: flex-start;
    background: transparent;
    border: 1px dashed var(--color-primary);
    color: var(--color-primary);
    padding: var(--spacing-2) var(--spacing-4);
    border-radius: var(--border-radius-md);
    cursor: pointer;
    font-size: var(--font-size-sm);
    transition: all 0.2s ease;

    &:hover {
      background: var(--color-primary-light);
    }

    &:focus {
      outline: 2px solid var(--color-primary);
      outline-offset: 2px;
    }
  }
}
```

---

*Continue to Part 8: Dashboard Components...*

---

## Part 8: Dashboard Components

### Task 8.1: TaskList Component

```javascript
// src/components/dashboard/TaskList/TaskList.jsx
import React, { useMemo } from 'react';
import PropTypes from 'prop-types';
import { useSelector } from 'react-redux';
import { selectTasksSlice } from '@store/slices/tasksSlice';
import ToDoTaskCard from '../ToDoTaskCard/ToDoTaskCard';
import DoneTaskCard from '../DoneTaskCard/DoneTaskCard';
import { TASK_STATUS } from '@utils/enums';
import './TaskList.scss';

/**
 * TaskList component - displays list of tasks grouped by status
 * Separates tasks into "To Do" and "Done" sections
 * @param {Object} props - Component props
 */
const TaskList = ({
  onTaskClick,
  showDone,
  className
}) => {
  const { tasks, isLoading, error } = useSelector(selectTasksSlice);

  // Separate tasks by status
  const { todoTasks, doneTasks } = useMemo(() => {
    const todo = [];
    const done = [];
    
    tasks.forEach((task) => {
      if (task.status === TASK_STATUS.COMPLETED) {
        done.push(task);
      } else {
        todo.push(task);
      }
    });
    
    return { todoTasks: todo, doneTasks: done };
  }, [tasks]);

  const handleTaskClick = (task) => {
    if (onTaskClick) {
      onTaskClick(task);
    }
  };

  if (isLoading) {
    return (
      <div className="task-list task-list--loading">
        <div className="task-list__skeleton">
          {[1, 2, 3].map((i) => (
            <div key={i} className="task-list__skeleton-item" />
          ))}
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="task-list task-list--error">
        <p className="task-list__error-message">
          Unable to load tasks. Please try again.
        </p>
      </div>
    );
  }

  if (tasks.length === 0) {
    return (
      <div className="task-list task-list--empty">
        <p className="task-list__empty-message">
          No tasks available at this time.
        </p>
      </div>
    );
  }

  return (
    <div className={`task-list ${className || ''}`.trim()}>
      {/* To Do Section */}
      {todoTasks.length > 0 && (
        <section className="task-list__section">
          <h2 className="task-list__section-title">
            To Do
            <span className="task-list__count">{todoTasks.length}</span>
          </h2>
          
          <div className="task-list__items">
            {todoTasks.map((task) => (
              <ToDoTaskCard
                key={task.id}
                task={task}
                onClick={() => handleTaskClick(task)}
              />
            ))}
          </div>
        </section>
      )}

      {/* Done Section */}
      {showDone && doneTasks.length > 0 && (
        <section className="task-list__section">
          <h2 className="task-list__section-title">
            Completed
            <span className="task-list__count">{doneTasks.length}</span>
          </h2>
          
          <div className="task-list__items">
            {doneTasks.map((task) => (
              <DoneTaskCard
                key={task.id}
                task={task}
                onClick={() => handleTaskClick(task)}
              />
            ))}
          </div>
        </section>
      )}
    </div>
  );
};

TaskList.propTypes = {
  onTaskClick: PropTypes.func,
  showDone: PropTypes.bool,
  className: PropTypes.string
};

TaskList.defaultProps = {
  showDone: true,
  className: ''
};

export default TaskList;
```

```scss
// src/components/dashboard/TaskList/TaskList.scss
.task-list {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-6);

  &--loading,
  &--error,
  &--empty {
    display: flex;
    align-items: center;
    justify-content: center;
    min-height: 200px;
  }

  &__section {
    background: var(--color-surface);
    border-radius: var(--border-radius-lg);
    padding: var(--spacing-4);
  }

  &__section-title {
    display: flex;
    align-items: center;
    gap: var(--spacing-2);
    font-size: var(--font-size-lg);
    font-weight: var(--font-weight-semibold);
    color: var(--color-text-primary);
    margin-bottom: var(--spacing-4);
    padding-bottom: var(--spacing-2);
    border-bottom: 1px solid var(--color-border-light);
  }

  &__count {
    display: inline-flex;
    align-items: center;
    justify-content: center;
    min-width: 24px;
    height: 24px;
    padding: 0 var(--spacing-2);
    background: var(--color-primary);
    color: var(--color-text-inverse);
    border-radius: var(--border-radius-full);
    font-size: var(--font-size-xs);
    font-weight: var(--font-weight-medium);
  }

  &__items {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-3);
  }

  &__skeleton {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-3);
    width: 100%;
  }

  &__skeleton-item {
    height: 80px;
    background: linear-gradient(
      90deg,
      var(--color-border-light) 25%,
      var(--color-surface) 50%,
      var(--color-border-light) 75%
    );
    background-size: 200% 100%;
    animation: shimmer 1.5s infinite;
    border-radius: var(--border-radius-md);
  }

  &__error-message,
  &__empty-message {
    color: var(--color-text-secondary);
    text-align: center;
  }
}

@keyframes shimmer {
  0% {
    background-position: -200% 0;
  }
  100% {
    background-position: 200% 0;
  }
}
```

### Task 8.2: ToDoTaskCard Component

```javascript
// src/components/dashboard/ToDoTaskCard/ToDoTaskCard.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Card, Badge, Icon } from 'ui-lib';
import { TASK_STATUS, TASK_PRIORITY } from '@utils/enums';
import { formatDate } from '@utils/formatters';
import './ToDoTaskCard.scss';

/**
 * ToDoTaskCard - Displays a task that is pending or in progress
 * Shows task title, description, due date, and priority
 * @param {Object} props - Component props
 */
const ToDoTaskCard = ({
  task,
  onClick,
  className
}) => {
  const { id, title, description, dueDate, priority, status } = task;

  const getPriorityBadge = () => {
    const priorityConfig = {
      [TASK_PRIORITY.HIGH]: { variant: 'error', label: 'High Priority' },
      [TASK_PRIORITY.MEDIUM]: { variant: 'warning', label: 'Medium' },
      [TASK_PRIORITY.LOW]: { variant: 'info', label: 'Low' }
    };
    
    const config = priorityConfig[priority] || priorityConfig[TASK_PRIORITY.LOW];
    return <Badge variant={config.variant}>{config.label}</Badge>;
  };

  const getStatusBadge = () => {
    const statusConfig = {
      [TASK_STATUS.PENDING]: { variant: 'warning', label: 'Pending' },
      [TASK_STATUS.IN_PROGRESS]: { variant: 'info', label: 'In Progress' },
      [TASK_STATUS.REVIEW]: { variant: 'primary', label: 'In Review' }
    };
    
    const config = statusConfig[status] || statusConfig[TASK_STATUS.PENDING];
    return <Badge variant={config.variant}>{config.label}</Badge>;
  };

  const isOverdue = () => {
    if (!dueDate) return false;
    return new Date(dueDate) < new Date();
  };

  const handleClick = () => {
    if (onClick) {
      onClick(task);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleClick();
    }
  };

  return (
    <Card
      className={`todo-task-card ${className || ''}`.trim()}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      tabIndex={0}
      role="button"
      aria-label={`Task: ${title}`}
    >
      <div className="todo-task-card__content">
        <div className="todo-task-card__header">
          <h3 className="todo-task-card__title">{title}</h3>
          <Icon 
            name="chevron-right" 
            className="todo-task-card__arrow" 
            size="md"
          />
        </div>

        {description && (
          <p className="todo-task-card__description">
            {description.length > 100 
              ? `${description.substring(0, 100)}...` 
              : description
            }
          </p>
        )}

        <div className="todo-task-card__footer">
          <div className="todo-task-card__badges">
            {getStatusBadge()}
            {getPriorityBadge()}
          </div>

          {dueDate && (
            <div className={`todo-task-card__due-date ${
              isOverdue() ? 'todo-task-card__due-date--overdue' : ''
            }`}>
              <Icon name="calendar" size="sm" />
              <span>{formatDate(dueDate)}</span>
              {isOverdue() && <span className="overdue-label">Overdue</span>}
            </div>
          )}
        </div>
      </div>
    </Card>
  );
};

ToDoTaskCard.propTypes = {
  task: PropTypes.shape({
    id: PropTypes.oneOfType([PropTypes.string, PropTypes.number]).isRequired,
    title: PropTypes.string.isRequired,
    description: PropTypes.string,
    dueDate: PropTypes.string,
    priority: PropTypes.string,
    status: PropTypes.string
  }).isRequired,
  onClick: PropTypes.func,
  className: PropTypes.string
};

ToDoTaskCard.defaultProps = {
  className: ''
};

export default ToDoTaskCard;
```

```scss
// src/components/dashboard/ToDoTaskCard/ToDoTaskCard.scss
.todo-task-card {
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid var(--color-border-light);

  &:hover {
    border-color: var(--color-primary);
    box-shadow: var(--shadow-md);
    transform: translateY(-2px);
  }

  &:focus {
    outline: 2px solid var(--color-primary);
    outline-offset: 2px;
  }

  &__content {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-3);
  }

  &__header {
    display: flex;
    align-items: flex-start;
    justify-content: space-between;
    gap: var(--spacing-2);
  }

  &__title {
    font-size: var(--font-size-md);
    font-weight: var(--font-weight-semibold);
    color: var(--color-text-primary);
    margin: 0;
    flex: 1;
  }

  &__arrow {
    color: var(--color-text-tertiary);
    flex-shrink: 0;
    transition: transform 0.2s ease;
  }

  &:hover &__arrow {
    transform: translateX(4px);
    color: var(--color-primary);
  }

  &__description {
    font-size: var(--font-size-sm);
    color: var(--color-text-secondary);
    margin: 0;
    line-height: 1.5;
  }

  &__footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: var(--spacing-2);
  }

  &__badges {
    display: flex;
    gap: var(--spacing-2);
  }

  &__due-date {
    display: flex;
    align-items: center;
    gap: var(--spacing-1);
    font-size: var(--font-size-xs);
    color: var(--color-text-secondary);

    &--overdue {
      color: var(--color-error);
      font-weight: var(--font-weight-medium);

      .overdue-label {
        margin-left: var(--spacing-1);
        padding: 2px 6px;
        background: var(--color-error-light);
        border-radius: var(--border-radius-sm);
      }
    }
  }
}
```

### Task 8.3: DoneTaskCard Component

```javascript
// src/components/dashboard/DoneTaskCard/DoneTaskCard.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Card, Badge, Icon } from 'ui-lib';
import { formatDate } from '@utils/formatters';
import './DoneTaskCard.scss';

/**
 * DoneTaskCard - Displays a completed task
 * Shows task title, completion date, and completed status
 * @param {Object} props - Component props
 */
const DoneTaskCard = ({
  task,
  onClick,
  className
}) => {
  const { id, title, description, completedDate } = task;

  const handleClick = () => {
    if (onClick) {
      onClick(task);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter' || e.key === ' ') {
      e.preventDefault();
      handleClick();
    }
  };

  return (
    <Card
      className={`done-task-card ${className || ''}`.trim()}
      onClick={handleClick}
      onKeyDown={handleKeyDown}
      tabIndex={0}
      role="button"
      aria-label={`Completed task: ${title}`}
    >
      <div className="done-task-card__content">
        <div className="done-task-card__header">
          <div className="done-task-card__check">
            <Icon name="check-circle" size="md" />
          </div>
          
          <div className="done-task-card__info">
            <h3 className="done-task-card__title">{title}</h3>
            
            {description && (
              <p className="done-task-card__description">
                {description.length > 80 
                  ? `${description.substring(0, 80)}...` 
                  : description
                }
              </p>
            )}
          </div>

          <Icon 
            name="chevron-right" 
            className="done-task-card__arrow" 
            size="md"
          />
        </div>

        <div className="done-task-card__footer">
          <Badge variant="success">Completed</Badge>
          
          {completedDate && (
            <span className="done-task-card__completed-date">
              <Icon name="calendar-check" size="sm" />
              Completed on {formatDate(completedDate)}
            </span>
          )}
        </div>
      </div>
    </Card>
  );
};

DoneTaskCard.propTypes = {
  task: PropTypes.shape({
    id: PropTypes.oneOfType([PropTypes.string, PropTypes.number]).isRequired,
    title: PropTypes.string.isRequired,
    description: PropTypes.string,
    completedDate: PropTypes.string
  }).isRequired,
  onClick: PropTypes.func,
  className: PropTypes.string
};

DoneTaskCard.defaultProps = {
  className: ''
};

export default DoneTaskCard;
```

```scss
// src/components/dashboard/DoneTaskCard/DoneTaskCard.scss
.done-task-card {
  cursor: pointer;
  transition: all 0.2s ease;
  border: 1px solid var(--color-border-light);
  background: var(--color-surface-secondary);
  opacity: 0.9;

  &:hover {
    border-color: var(--color-success);
    opacity: 1;
  }

  &:focus {
    outline: 2px solid var(--color-success);
    outline-offset: 2px;
  }

  &__content {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-3);
  }

  &__header {
    display: flex;
    align-items: flex-start;
    gap: var(--spacing-3);
  }

  &__check {
    flex-shrink: 0;
    color: var(--color-success);
  }

  &__info {
    flex: 1;
    min-width: 0;
  }

  &__title {
    font-size: var(--font-size-md);
    font-weight: var(--font-weight-medium);
    color: var(--color-text-secondary);
    margin: 0;
    text-decoration: line-through;
    text-decoration-color: var(--color-text-tertiary);
  }

  &__description {
    font-size: var(--font-size-sm);
    color: var(--color-text-tertiary);
    margin: var(--spacing-1) 0 0;
    line-height: 1.4;
  }

  &__arrow {
    flex-shrink: 0;
    color: var(--color-text-tertiary);
    transition: transform 0.2s ease;
  }

  &:hover &__arrow {
    transform: translateX(4px);
    color: var(--color-success);
  }

  &__footer {
    display: flex;
    align-items: center;
    justify-content: space-between;
    flex-wrap: wrap;
    gap: var(--spacing-2);
    padding-left: calc(24px + var(--spacing-3));
  }

  &__completed-date {
    display: flex;
    align-items: center;
    gap: var(--spacing-1);
    font-size: var(--font-size-xs);
    color: var(--color-text-tertiary);
  }
}
```

---

*Continue to Part 9: Page Implementations...*

---

## Part 9: Page Implementations

### Task 9.1: LoginPage

```javascript
// src/pages/LoginPage/LoginPage.jsx
import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import { Input, Button, Card, Alert, useForm } from 'ui-lib';
import PageContainer from '@components/common/PageContainer/PageContainer';
import { loginRequest, selectAuthSlice, clearAuthError } from '@store/slices/authSlice';
import { ROUTES } from '@utils/constants';
import './LoginPage.scss';

/**
 * LoginPage - User authentication page
 * Collects username and password, dispatches login saga
 */
const LoginPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { isAuthenticated, isLoading, error } = useSelector(selectAuthSlice);
  
  const [credentials, setCredentials] = useState({
    username: '',
    password: ''
  });

  // Redirect to dashboard if already authenticated
  useEffect(() => {
    if (isAuthenticated) {
      navigate(ROUTES.DASHBOARD, { replace: true });
    }
  }, [isAuthenticated, navigate]);

  // Clear auth errors on mount
  useEffect(() => {
    dispatch(clearAuthError());
  }, [dispatch]);

  const handleChange = (field) => (e) => {
    setCredentials((prev) => ({
      ...prev,
      [field]: e.target.value
    }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    dispatch(loginRequest(credentials));
  };

  const isValid = credentials.username.length >= 3 && 
                  credentials.password.length >= 8;

  return (
    <PageContainer className="login-page" showHeader={false} showFooter={false}>
      <div className="login-page__container">
        <Card className="login-page__card">
          <div className="login-page__header">
            <h1 className="login-page__title">Welcome Back</h1>
            <p className="login-page__subtitle">Sign in to continue</p>
          </div>

          {error && (
            <Alert variant="error" dismissible onDismiss={() => dispatch(clearAuthError())}>
              {error}
            </Alert>
          )}

          <form onSubmit={handleSubmit} className="login-page__form">
            <Input
              fieldId="username"
              label="Username"
              type="text"
              required
              minLength={3}
              placeholder="Enter your username"
              value={credentials.username}
              onChange={handleChange('username')}
              autoComplete="username"
            />

            <Input
              fieldId="password"
              label="Password"
              type="password"
              required
              minLength={8}
              placeholder="Enter your password"
              value={credentials.password}
              onChange={handleChange('password')}
              autoComplete="current-password"
            />

            <Button
              type="submit"
              variant="primary"
              fullWidth
              isLoading={isLoading}
              disabled={!isValid || isLoading}
            >
              {isLoading ? 'Signing in...' : 'Sign In'}
            </Button>
          </form>
        </Card>
      </div>
    </PageContainer>
  );
};

export default LoginPage;
```

```scss
// src/pages/LoginPage/LoginPage.scss
.login-page {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 100vh;
  background: var(--color-background);

  &__container {
    width: 100%;
    max-width: 400px;
    padding: var(--spacing-4);
  }

  &__card {
    padding: var(--spacing-8);
  }

  &__header {
    text-align: center;
    margin-bottom: var(--spacing-6);
  }

  &__title {
    font-size: var(--font-size-2xl);
    font-weight: var(--font-weight-bold);
    color: var(--color-text-primary);
    margin: 0 0 var(--spacing-2);
  }

  &__subtitle {
    font-size: var(--font-size-md);
    color: var(--color-text-secondary);
    margin: 0;
  }

  &__form {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-4);
  }
}
```

### Task 9.2: DashboardPage

```javascript
// src/pages/DashboardPage/DashboardPage.jsx
import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate } from 'react-router-dom';
import PageContainer from '@components/common/PageContainer/PageContainer';
import PageBody from '@components/common/PageBody/PageBody';
import TaskList from '@components/dashboard/TaskList/TaskList';
import { fetchTasksRequest, selectTasksSlice } from '@store/slices/tasksSlice';
import { selectAuthSlice } from '@store/slices/authSlice';
import { ROUTES, TASK_ROUTES } from '@utils/constants';
import './DashboardPage.scss';

/**
 * DashboardPage - Main dashboard with task list
 * Displays To Do and Completed tasks
 */
const DashboardPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { user } = useSelector(selectAuthSlice);
  const { tasks, isLoading } = useSelector(selectTasksSlice);

  // Fetch tasks on mount
  useEffect(() => {
    dispatch(fetchTasksRequest());
  }, [dispatch]);

  const handleTaskClick = (task) => {
    // Navigate to appropriate route based on task type
    const taskRoute = TASK_ROUTES[task.type] || ROUTES.TASK_DETAILS;
    navigate(`${taskRoute}/${task.id}`);
  };

  const getGreeting = () => {
    const hour = new Date().getHours();
    if (hour < 12) return 'Good morning';
    if (hour < 18) return 'Good afternoon';
    return 'Good evening';
  };

  return (
    <PageContainer className="dashboard-page">
      <PageBody>
        <header className="dashboard-page__header">
          <h1 className="dashboard-page__greeting">
            {getGreeting()}, {user?.firstName || 'User'}
          </h1>
          <p className="dashboard-page__subtitle">
            Here's what needs your attention
          </p>
        </header>

        <section className="dashboard-page__tasks">
          <TaskList
            onTaskClick={handleTaskClick}
            showDone
          />
        </section>
      </PageBody>
    </PageContainer>
  );
};

export default DashboardPage;
```

```scss
// src/pages/DashboardPage/DashboardPage.scss
.dashboard-page {
  &__header {
    margin-bottom: var(--spacing-6);
  }

  &__greeting {
    font-size: var(--font-size-2xl);
    font-weight: var(--font-weight-bold);
    color: var(--color-text-primary);
    margin: 0 0 var(--spacing-1);
  }

  &__subtitle {
    font-size: var(--font-size-md);
    color: var(--color-text-secondary);
    margin: 0;
  }

  &__tasks {
    margin-top: var(--spacing-4);
  }
}
```

### Task 9.3: EntityAndIndividualPage

```javascript
// src/pages/EntityAndIndividualPage/EntityAndIndividualPage.jsx
import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import PageContainer from '@components/common/PageContainer/PageContainer';
import PageBody from '@components/common/PageBody/PageBody';
import EntityAndIndividualForm from '@components/forms/EntityAndIndividualForm/EntityAndIndividualForm';
import { Alert } from 'ui-lib';
import { 
  fetchFormDataRequest, 
  submitFormDataRequest,
  selectFormsSlice,
  clearFormError 
} from '@store/slices/formsSlice';
import { setCurrentStep, setNextStep } from '@store/slices/navigationSlice';
import { ROUTES, FORM_IDS, STEPS } from '@utils/constants';
import './EntityAndIndividualPage.scss';

/**
 * EntityAndIndividualPage - Collects entity and individual information
 * Step 1 of the multi-step workflow
 */
const EntityAndIndividualPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { taskId } = useParams();
  const { isLoading, isSubmitting, error, savedData } = useSelector(selectFormsSlice);

  // Fetch existing form data if available
  useEffect(() => {
    if (taskId) {
      dispatch(fetchFormDataRequest({ 
        taskId, 
        formId: FORM_IDS.ENTITY_AND_INDIVIDUAL 
      }));
    }
    dispatch(setCurrentStep(STEPS.ENTITY_AND_INDIVIDUAL));
  }, [dispatch, taskId]);

  const handleSubmit = (formData) => {
    dispatch(submitFormDataRequest({
      taskId,
      formId: FORM_IDS.ENTITY_AND_INDIVIDUAL,
      data: formData,
      onSuccess: () => {
        dispatch(setNextStep());
        navigate(`${ROUTES.CONTROL_INDIVIDUAL}/${taskId}`);
      }
    }));
  };

  const handleCancel = () => {
    navigate(ROUTES.DASHBOARD);
  };

  return (
    <PageContainer className="entity-individual-page">
      <PageBody>
        <header className="entity-individual-page__header">
          <h1 className="entity-individual-page__title">
            Entity & Individual Information
          </h1>
          <p className="entity-individual-page__description">
            Please provide information about the entity and yourself.
          </p>
        </header>

        {error && (
          <Alert 
            variant="error" 
            dismissible 
            onDismiss={() => dispatch(clearFormError())}
          >
            {error}
          </Alert>
        )}

        <EntityAndIndividualForm
          onSubmit={handleSubmit}
          onCancel={handleCancel}
          isLoading={isLoading || isSubmitting}
        />
      </PageBody>
    </PageContainer>
  );
};

export default EntityAndIndividualPage;
```

### Task 9.4: ControlIndividualPage

```javascript
// src/pages/ControlIndividualPage/ControlIndividualPage.jsx
import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import PageContainer from '@components/common/PageContainer/PageContainer';
import PageBody from '@components/common/PageBody/PageBody';
import ControlIndividualForm from '@components/forms/ControlIndividualForm/ControlIndividualForm';
import { Alert } from 'ui-lib';
import { 
  fetchFormDataRequest, 
  submitFormDataRequest,
  selectFormsSlice,
  clearFormError 
} from '@store/slices/formsSlice';
import { setCurrentStep, setNextStep, setPrevStep } from '@store/slices/navigationSlice';
import { ROUTES, FORM_IDS, STEPS } from '@utils/constants';
import './ControlIndividualPage.scss';

/**
 * ControlIndividualPage - Collects control individual information
 * Step 2 of the multi-step workflow
 */
const ControlIndividualPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { taskId } = useParams();
  const { isLoading, isSubmitting, error, savedData } = useSelector(selectFormsSlice);

  useEffect(() => {
    if (taskId) {
      dispatch(fetchFormDataRequest({ 
        taskId, 
        formId: FORM_IDS.CONTROL_INDIVIDUAL 
      }));
    }
    dispatch(setCurrentStep(STEPS.CONTROL_INDIVIDUAL));
  }, [dispatch, taskId]);

  const handleSubmit = (formData) => {
    dispatch(submitFormDataRequest({
      taskId,
      formId: FORM_IDS.CONTROL_INDIVIDUAL,
      data: formData,
      onSuccess: () => {
        dispatch(setNextStep());
        navigate(`${ROUTES.BENEFICIAL_OWNER}/${taskId}`);
      }
    }));
  };

  const handleCancel = () => {
    dispatch(setPrevStep());
    navigate(`${ROUTES.ENTITY_AND_INDIVIDUAL}/${taskId}`);
  };

  return (
    <PageContainer className="control-individual-page">
      <PageBody>
        <header className="control-individual-page__header">
          <h1 className="control-individual-page__title">
            Control Individual Information
          </h1>
          <p className="control-individual-page__description">
            Identify who has significant control over the entity.
          </p>
        </header>

        {error && (
          <Alert 
            variant="error" 
            dismissible 
            onDismiss={() => dispatch(clearFormError())}
          >
            {error}
          </Alert>
        )}

        <ControlIndividualForm
          onSubmit={handleSubmit}
          onCancel={handleCancel}
          isLoading={isLoading || isSubmitting}
        />
      </PageBody>
    </PageContainer>
  );
};

export default ControlIndividualPage;
```

### Task 9.5: BeneficialOwnerPage

```javascript
// src/pages/BeneficialOwnerPage/BeneficialOwnerPage.jsx
import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import PageContainer from '@components/common/PageContainer/PageContainer';
import PageBody from '@components/common/PageBody/PageBody';
import BeneficialOwnerForm from '@components/forms/BeneficialOwnerForm/BeneficialOwnerForm';
import { Alert, Card } from 'ui-lib';
import { 
  fetchFormDataRequest, 
  submitFormDataRequest,
  selectFormsSlice,
  clearFormError 
} from '@store/slices/formsSlice';
import { setCurrentStep, setNextStep, setPrevStep } from '@store/slices/navigationSlice';
import { ROUTES, FORM_IDS, STEPS } from '@utils/constants';
import './BeneficialOwnerPage.scss';

/**
 * BeneficialOwnerPage - Collects beneficial owner information
 * Step 3 of the multi-step workflow
 * Supports multiple beneficial owners (up to 4)
 */
const BeneficialOwnerPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { taskId } = useParams();
  const { isLoading, isSubmitting, error, savedData } = useSelector(selectFormsSlice);
  
  // Track current owner being edited and total owners
  const [currentOwnerIndex, setCurrentOwnerIndex] = useState(0);
  const [owners, setOwners] = useState([{}]);

  useEffect(() => {
    if (taskId) {
      dispatch(fetchFormDataRequest({ 
        taskId, 
        formId: FORM_IDS.BENEFICIAL_OWNER 
      }));
    }
    dispatch(setCurrentStep(STEPS.BENEFICIAL_OWNER));
  }, [dispatch, taskId]);

  const handleSubmit = (formData) => {
    // Save current owner data
    const updatedOwners = [...owners];
    updatedOwners[currentOwnerIndex] = formData;
    setOwners(updatedOwners);

    dispatch(submitFormDataRequest({
      taskId,
      formId: FORM_IDS.BENEFICIAL_OWNER,
      data: { owners: updatedOwners },
      onSuccess: () => {
        dispatch(setNextStep());
        navigate(`${ROUTES.UPLOAD_DOCUMENTS}/${taskId}`);
      }
    }));
  };

  const handleCancel = () => {
    if (currentOwnerIndex > 0) {
      // Go back to previous owner
      setCurrentOwnerIndex(currentOwnerIndex - 1);
    } else {
      dispatch(setPrevStep());
      navigate(`${ROUTES.CONTROL_INDIVIDUAL}/${taskId}`);
    }
  };

  const handleAddMore = () => {
    if (owners.length < 4) {
      setOwners([...owners, {}]);
      setCurrentOwnerIndex(owners.length);
    }
  };

  return (
    <PageContainer className="beneficial-owner-page">
      <PageBody>
        <header className="beneficial-owner-page__header">
          <h1 className="beneficial-owner-page__title">
            Beneficial Owner Information
          </h1>
          <p className="beneficial-owner-page__description">
            Identify individuals who own 25% or more of the entity.
          </p>
        </header>

        {/* Progress indicator for multiple owners */}
        {owners.length > 1 && (
          <div className="beneficial-owner-page__progress">
            <span>Owner {currentOwnerIndex + 1} of {owners.length}</span>
          </div>
        )}

        {error && (
          <Alert 
            variant="error" 
            dismissible 
            onDismiss={() => dispatch(clearFormError())}
          >
            {error}
          </Alert>
        )}

        <BeneficialOwnerForm
          ownerIndex={currentOwnerIndex}
          totalOwners={owners.length}
          onSubmit={handleSubmit}
          onCancel={handleCancel}
          onAddMore={handleAddMore}
          isLoading={isLoading || isSubmitting}
        />
      </PageBody>
    </PageContainer>
  );
};

export default BeneficialOwnerPage;
```

### Task 9.6: UploadDocumentsPage

```javascript
// src/pages/UploadDocumentsPage/UploadDocumentsPage.jsx
import React, { useState, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import PageContainer from '@components/common/PageContainer/PageContainer';
import PageBody from '@components/common/PageBody/PageBody';
import FormContainer from '@components/common/FormContainer/FormContainer';
import FormButtons from '@components/common/FormButtons/FormButtons';
import { Alert, Card, Button, Icon } from 'ui-lib';
import { 
  uploadFileRequest,
  fetchUploadedFilesRequest,
  selectFormsSlice,
  clearFormError 
} from '@store/slices/formsSlice';
import { setCurrentStep, setNextStep, setPrevStep } from '@store/slices/navigationSlice';
import { ROUTES, FORM_IDS, STEPS, ALLOWED_FILE_TYPES, MAX_FILE_SIZE } from '@utils/constants';
import { formatFileSize } from '@utils/formatters';
import './UploadDocumentsPage.scss';

/**
 * UploadDocumentsPage - Document upload step
 * Step 4 of the multi-step workflow
 */
const UploadDocumentsPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { taskId } = useParams();
  const { isLoading, isSubmitting, error, uploadedFiles } = useSelector(selectFormsSlice);
  
  const [files, setFiles] = useState([]);
  const [uploadErrors, setUploadErrors] = useState([]);

  useEffect(() => {
    if (taskId) {
      dispatch(fetchUploadedFilesRequest({ taskId }));
    }
    dispatch(setCurrentStep(STEPS.UPLOAD_DOCUMENTS));
  }, [dispatch, taskId]);

  const validateFile = (file) => {
    const errors = [];
    
    if (!ALLOWED_FILE_TYPES.includes(file.type)) {
      errors.push(`${file.name}: File type not allowed`);
    }
    
    if (file.size > MAX_FILE_SIZE) {
      errors.push(`${file.name}: File exceeds maximum size of ${formatFileSize(MAX_FILE_SIZE)}`);
    }
    
    return errors;
  };

  const handleFileSelect = (e) => {
    const selectedFiles = Array.from(e.target.files);
    const allErrors = [];
    const validFiles = [];

    selectedFiles.forEach((file) => {
      const fileErrors = validateFile(file);
      if (fileErrors.length > 0) {
        allErrors.push(...fileErrors);
      } else {
        validFiles.push(file);
      }
    });

    setUploadErrors(allErrors);
    
    if (validFiles.length > 0) {
      setFiles([...files, ...validFiles]);
      
      // Upload each file
      validFiles.forEach((file) => {
        dispatch(uploadFileRequest({ taskId, file }));
      });
    }
  };

  const handleRemoveFile = (index) => {
    setFiles(files.filter((_, i) => i !== index));
  };

  const handleSubmit = () => {
    navigate(`${ROUTES.ESIGN}/${taskId}`);
    dispatch(setNextStep());
  };

  const handleCancel = () => {
    dispatch(setPrevStep());
    navigate(`${ROUTES.BENEFICIAL_OWNER}/${taskId}`);
  };

  const allUploadedFiles = [...(uploadedFiles || []), ...files];
  const hasFiles = allUploadedFiles.length > 0;

  return (
    <PageContainer className="upload-documents-page">
      <PageBody>
        <header className="upload-documents-page__header">
          <h1 className="upload-documents-page__title">
            Upload Documents
          </h1>
          <p className="upload-documents-page__description">
            Please upload the required identification documents.
          </p>
        </header>

        {error && (
          <Alert 
            variant="error" 
            dismissible 
            onDismiss={() => dispatch(clearFormError())}
          >
            {error}
          </Alert>
        )}

        {uploadErrors.length > 0 && (
          <Alert variant="warning" dismissible onDismiss={() => setUploadErrors([])}>
            <ul className="upload-documents-page__error-list">
              {uploadErrors.map((err, i) => (
                <li key={i}>{err}</li>
              ))}
            </ul>
          </Alert>
        )}

        <FormContainer formId={FORM_IDS.UPLOAD_DOCUMENTS}>
          {/* Upload zone */}
          <Card className="upload-documents-page__upload-zone">
            <div className="upload-documents-page__upload-content">
              <Icon name="cloud-upload" size="xl" />
              <p className="upload-documents-page__upload-text">
                Drag and drop files here, or click to browse
              </p>
              <p className="upload-documents-page__upload-hint">
                Accepted: PDF, JPG, PNG (Max {formatFileSize(MAX_FILE_SIZE)})
              </p>
              <input
                type="file"
                multiple
                accept={ALLOWED_FILE_TYPES.join(',')}
                onChange={handleFileSelect}
                className="upload-documents-page__file-input"
                aria-label="Upload files"
              />
            </div>
          </Card>

          {/* File list */}
          {hasFiles && (
            <div className="upload-documents-page__file-list">
              <h3 className="upload-documents-page__file-list-title">
                Uploaded Files ({allUploadedFiles.length})
              </h3>
              
              {allUploadedFiles.map((file, index) => (
                <Card key={index} className="upload-documents-page__file-item">
                  <div className="upload-documents-page__file-info">
                    <Icon name="file" size="md" />
                    <span className="upload-documents-page__file-name">
                      {file.name}
                    </span>
                    <span className="upload-documents-page__file-size">
                      {formatFileSize(file.size)}
                    </span>
                  </div>
                  <Button
                    variant="ghost"
                    size="sm"
                    onClick={() => handleRemoveFile(index)}
                    aria-label={`Remove ${file.name}`}
                  >
                    <Icon name="trash" size="sm" />
                  </Button>
                </Card>
              ))}
            </div>
          )}

          <FormButtons
            submitLabel="Continue"
            cancelLabel="Back"
            onCancel={handleCancel}
            onSubmit={handleSubmit}
            isSubmitting={isSubmitting}
            isDisabled={!hasFiles}
            showCancel
          />
        </FormContainer>
      </PageBody>
    </PageContainer>
  );
};

export default UploadDocumentsPage;
```

### Task 9.7: ESignPage

```javascript
// src/pages/ESignPage/ESignPage.jsx
import React, { useState, useEffect, useRef } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import PageContainer from '@components/common/PageContainer/PageContainer';
import PageBody from '@components/common/PageBody/PageBody';
import FormContainer from '@components/common/FormContainer/FormContainer';
import FormButtons from '@components/common/FormButtons/FormButtons';
import { Alert, Card, Checkbox, Button } from 'ui-lib';
import { 
  submitFormDataRequest,
  selectFormsSlice,
  clearFormError 
} from '@store/slices/formsSlice';
import { setCurrentStep, setNextStep, setPrevStep } from '@store/slices/navigationSlice';
import { ROUTES, FORM_IDS, STEPS } from '@utils/constants';
import './ESignPage.scss';

/**
 * ESignPage - Electronic signature step
 * Step 5 of the multi-step workflow
 */
const ESignPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { taskId } = useParams();
  const { isLoading, isSubmitting, error } = useSelector(selectFormsSlice);
  
  const canvasRef = useRef(null);
  const [isAgreed, setIsAgreed] = useState(false);
  const [hasSignature, setHasSignature] = useState(false);
  const [isDrawing, setIsDrawing] = useState(false);

  useEffect(() => {
    dispatch(setCurrentStep(STEPS.ESIGN));
    initCanvas();
  }, [dispatch]);

  const initCanvas = () => {
    const canvas = canvasRef.current;
    if (canvas) {
      const ctx = canvas.getContext('2d');
      ctx.strokeStyle = '#1a1a2e';
      ctx.lineWidth = 2;
      ctx.lineCap = 'round';
      ctx.lineJoin = 'round';
    }
  };

  const getPosition = (e) => {
    const canvas = canvasRef.current;
    const rect = canvas.getBoundingClientRect();
    const clientX = e.touches ? e.touches[0].clientX : e.clientX;
    const clientY = e.touches ? e.touches[0].clientY : e.clientY;
    
    return {
      x: clientX - rect.left,
      y: clientY - rect.top
    };
  };

  const startDrawing = (e) => {
    e.preventDefault();
    setIsDrawing(true);
    const pos = getPosition(e);
    const ctx = canvasRef.current.getContext('2d');
    ctx.beginPath();
    ctx.moveTo(pos.x, pos.y);
  };

  const draw = (e) => {
    if (!isDrawing) return;
    e.preventDefault();
    const pos = getPosition(e);
    const ctx = canvasRef.current.getContext('2d');
    ctx.lineTo(pos.x, pos.y);
    ctx.stroke();
    setHasSignature(true);
  };

  const stopDrawing = () => {
    setIsDrawing(false);
  };

  const clearSignature = () => {
    const canvas = canvasRef.current;
    const ctx = canvas.getContext('2d');
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    setHasSignature(false);
  };

  const handleSubmit = () => {
    const canvas = canvasRef.current;
    const signatureData = canvas.toDataURL('image/png');

    dispatch(submitFormDataRequest({
      taskId,
      formId: FORM_IDS.ESIGN,
      data: { 
        signature: signatureData, 
        agreed: isAgreed,
        signedAt: new Date().toISOString()
      },
      onSuccess: () => {
        dispatch(setNextStep());
        navigate(`${ROUTES.CONFIRMATION}/${taskId}`);
      }
    }));
  };

  const handleCancel = () => {
    dispatch(setPrevStep());
    navigate(`${ROUTES.UPLOAD_DOCUMENTS}/${taskId}`);
  };

  const isValid = isAgreed && hasSignature;

  return (
    <PageContainer className="esign-page">
      <PageBody>
        <header className="esign-page__header">
          <h1 className="esign-page__title">Electronic Signature</h1>
          <p className="esign-page__description">
            Please review the agreement and provide your signature.
          </p>
        </header>

        {error && (
          <Alert 
            variant="error" 
            dismissible 
            onDismiss={() => dispatch(clearFormError())}
          >
            {error}
          </Alert>
        )}

        <FormContainer formId={FORM_IDS.ESIGN}>
          {/* Agreement section */}
          <Card className="esign-page__agreement">
            <h3 className="esign-page__agreement-title">Terms and Conditions</h3>
            <div className="esign-page__agreement-content">
              <p>
                By signing below, I certify that all information provided is 
                accurate and complete to the best of my knowledge. I understand 
                that any false statements may result in denial of services.
              </p>
              <p>
                I authorize the verification of any information provided and 
                agree to the terms of service and privacy policy.
              </p>
            </div>
            
            <Checkbox
              fieldId="agreeTerms"
              label="I have read and agree to the terms and conditions"
              checked={isAgreed}
              onChange={(e) => setIsAgreed(e.target.checked)}
            />
          </Card>

          {/* Signature pad */}
          <Card className="esign-page__signature-pad">
            <div className="esign-page__signature-header">
              <h3 className="esign-page__signature-title">Your Signature</h3>
              {hasSignature && (
                <Button variant="ghost" size="sm" onClick={clearSignature}>
                  Clear
                </Button>
              )}
            </div>
            
            <div className="esign-page__canvas-container">
              <canvas
                ref={canvasRef}
                width={400}
                height={150}
                className="esign-page__canvas"
                onMouseDown={startDrawing}
                onMouseMove={draw}
                onMouseUp={stopDrawing}
                onMouseLeave={stopDrawing}
                onTouchStart={startDrawing}
                onTouchMove={draw}
                onTouchEnd={stopDrawing}
              />
              {!hasSignature && (
                <p className="esign-page__canvas-hint">
                  Draw your signature above
                </p>
              )}
            </div>
          </Card>

          <FormButtons
            submitLabel="Submit Application"
            cancelLabel="Back"
            onCancel={handleCancel}
            onSubmit={handleSubmit}
            isSubmitting={isSubmitting}
            isDisabled={!isValid}
            showCancel
          />
        </FormContainer>
      </PageBody>
    </PageContainer>
  );
};

export default ESignPage;
```

### Task 9.8: ConfirmationPage

```javascript
// src/pages/ConfirmationPage/ConfirmationPage.jsx
import React, { useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import PageContainer from '@components/common/PageContainer/PageContainer';
import PageBody from '@components/common/PageBody/PageBody';
import { Card, Button, Icon } from 'ui-lib';
import { selectFormsSlice, resetForms } from '@store/slices/formsSlice';
import { resetNavigation } from '@store/slices/navigationSlice';
import { ROUTES } from '@utils/constants';
import './ConfirmationPage.scss';

/**
 * ConfirmationPage - Final step showing submission confirmation
 * Displays success message and next steps
 */
const ConfirmationPage = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { taskId } = useParams();
  const { submittedAt, confirmationNumber } = useSelector(selectFormsSlice);

  const handleReturnToDashboard = () => {
    dispatch(resetForms());
    dispatch(resetNavigation());
    navigate(ROUTES.DASHBOARD);
  };

  const handleStartNewApplication = () => {
    dispatch(resetForms());
    dispatch(resetNavigation());
    navigate(ROUTES.ENTITY_AND_INDIVIDUAL);
  };

  return (
    <PageContainer className="confirmation-page">
      <PageBody>
        <div className="confirmation-page__content">
          <div className="confirmation-page__icon">
            <Icon name="check-circle" size="xxl" />
          </div>

          <h1 className="confirmation-page__title">
            Application Submitted Successfully!
          </h1>

          <p className="confirmation-page__message">
            Thank you for completing your application. Your submission has been 
            received and is being processed.
          </p>

          <Card className="confirmation-page__details">
            <div className="confirmation-page__detail-row">
              <span className="confirmation-page__detail-label">
                Confirmation Number:
              </span>
              <span className="confirmation-page__detail-value">
                {confirmationNumber || taskId}
              </span>
            </div>
            
            {submittedAt && (
              <div className="confirmation-page__detail-row">
                <span className="confirmation-page__detail-label">
                  Submitted On:
                </span>
                <span className="confirmation-page__detail-value">
                  {new Date(submittedAt).toLocaleDateString('en-US', {
                    weekday: 'long',
                    year: 'numeric',
                    month: 'long',
                    day: 'numeric',
                    hour: '2-digit',
                    minute: '2-digit'
                  })}
                </span>
              </div>
            )}
          </Card>

          <div className="confirmation-page__next-steps">
            <h2 className="confirmation-page__next-steps-title">What's Next?</h2>
            <ul className="confirmation-page__steps-list">
              <li>Our team will review your application within 2-3 business days</li>
              <li>You will receive an email notification once the review is complete</li>
              <li>You can track your application status in your dashboard</li>
            </ul>
          </div>

          <div className="confirmation-page__actions">
            <Button 
              variant="primary" 
              onClick={handleReturnToDashboard}
            >
              Return to Dashboard
            </Button>
            
            <Button 
              variant="secondary" 
              onClick={handleStartNewApplication}
            >
              Start New Application
            </Button>
          </div>
        </div>
      </PageBody>
    </PageContainer>
  );
};

export default ConfirmationPage;
```

```scss
// src/pages/ConfirmationPage/ConfirmationPage.scss
.confirmation-page {
  &__content {
    max-width: 600px;
    margin: 0 auto;
    text-align: center;
    padding: var(--spacing-8) 0;
  }

  &__icon {
    color: var(--color-success);
    margin-bottom: var(--spacing-6);
  }

  &__title {
    font-size: var(--font-size-2xl);
    font-weight: var(--font-weight-bold);
    color: var(--color-text-primary);
    margin: 0 0 var(--spacing-4);
  }

  &__message {
    font-size: var(--font-size-md);
    color: var(--color-text-secondary);
    margin: 0 0 var(--spacing-6);
    line-height: 1.6;
  }

  &__details {
    text-align: left;
    margin-bottom: var(--spacing-6);
    padding: var(--spacing-4);
  }

  &__detail-row {
    display: flex;
    justify-content: space-between;
    padding: var(--spacing-2) 0;
    border-bottom: 1px solid var(--color-border-light);

    &:last-child {
      border-bottom: none;
    }
  }

  &__detail-label {
    color: var(--color-text-secondary);
    font-size: var(--font-size-sm);
  }

  &__detail-value {
    color: var(--color-text-primary);
    font-weight: var(--font-weight-medium);
    font-size: var(--font-size-sm);
  }

  &__next-steps {
    text-align: left;
    margin-bottom: var(--spacing-8);
  }

  &__next-steps-title {
    font-size: var(--font-size-lg);
    font-weight: var(--font-weight-semibold);
    color: var(--color-text-primary);
    margin: 0 0 var(--spacing-3);
  }

  &__steps-list {
    margin: 0;
    padding-left: var(--spacing-5);
    color: var(--color-text-secondary);
    line-height: 1.8;

    li {
      margin-bottom: var(--spacing-2);
    }
  }

  &__actions {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-3);

    @media (min-width: 480px) {
      flex-direction: row;
      justify-content: center;
    }
  }
}
```

---

*Continue to Part 10: Navigation Flows...*

---

## Part 10: Navigation Flows

### Task 10.1: Navigation Flow Constants

```javascript
// src/utils/navigationFlows.js
import { ROUTES, STEPS } from './constants';

/**
 * Navigation flow definitions for the application
 * Each flow represents a user journey through the application
 */

// Flow 1: Login to Dashboard
export const LOGIN_FLOW = {
  id: 'login',
  name: 'Authentication Flow',
  steps: [
    {
      step: STEPS.LOGIN,
      route: ROUTES.LOGIN,
      title: 'Sign In',
      canGoBack: false
    },
    {
      step: STEPS.DASHBOARD,
      route: ROUTES.DASHBOARD,
      title: 'Dashboard',
      canGoBack: false
    }
  ]
};

// Flow 2: Main Application Flow
export const APPLICATION_FLOW = {
  id: 'application',
  name: 'Application Flow',
  steps: [
    {
      step: STEPS.ENTITY_AND_INDIVIDUAL,
      route: ROUTES.ENTITY_AND_INDIVIDUAL,
      title: 'Entity & Individual',
      shortTitle: 'Entity Info',
      canGoBack: true,
      backRoute: ROUTES.DASHBOARD
    },
    {
      step: STEPS.CONTROL_INDIVIDUAL,
      route: ROUTES.CONTROL_INDIVIDUAL,
      title: 'Control Individual',
      shortTitle: 'Control',
      canGoBack: true,
      backRoute: ROUTES.ENTITY_AND_INDIVIDUAL
    },
    {
      step: STEPS.BENEFICIAL_OWNER,
      route: ROUTES.BENEFICIAL_OWNER,
      title: 'Beneficial Owners',
      shortTitle: 'Owners',
      canGoBack: true,
      backRoute: ROUTES.CONTROL_INDIVIDUAL
    },
    {
      step: STEPS.UPLOAD_DOCUMENTS,
      route: ROUTES.UPLOAD_DOCUMENTS,
      title: 'Upload Documents',
      shortTitle: 'Documents',
      canGoBack: true,
      backRoute: ROUTES.BENEFICIAL_OWNER
    },
    {
      step: STEPS.ESIGN,
      route: ROUTES.ESIGN,
      title: 'Electronic Signature',
      shortTitle: 'E-Sign',
      canGoBack: true,
      backRoute: ROUTES.UPLOAD_DOCUMENTS
    },
    {
      step: STEPS.CONFIRMATION,
      route: ROUTES.CONFIRMATION,
      title: 'Confirmation',
      shortTitle: 'Complete',
      canGoBack: false,
      isFinal: true
    }
  ]
};

// Flow 3: Logout Flow
export const LOGOUT_FLOW = {
  id: 'logout',
  name: 'Logout Flow',
  steps: [
    {
      step: 'confirm_logout',
      title: 'Confirm Logout',
      action: 'SHOW_LOGOUT_MODAL'
    },
    {
      step: 'logout',
      title: 'Logging Out',
      action: 'DISPATCH_LOGOUT'
    },
    {
      step: 'redirect',
      route: ROUTES.LOGIN,
      title: 'Redirecting',
      action: 'NAVIGATE_LOGIN'
    }
  ]
};

/**
 * Get the step configuration for a given route
 * @param {string} route - Current route path
 * @returns {Object|null} Step configuration
 */
export const getStepByRoute = (route) => {
  // Check application flow
  const appStep = APPLICATION_FLOW.steps.find((s) => route.startsWith(s.route));
  if (appStep) return { ...appStep, flow: APPLICATION_FLOW };

  // Check login flow
  const loginStep = LOGIN_FLOW.steps.find((s) => route === s.route);
  if (loginStep) return { ...loginStep, flow: LOGIN_FLOW };

  return null;
};

/**
 * Get the next step in a flow
 * @param {string} currentStep - Current step identifier
 * @param {string} flowId - Flow identifier
 * @returns {Object|null} Next step configuration
 */
export const getNextStep = (currentStep, flowId = 'application') => {
  const flow = flowId === 'application' ? APPLICATION_FLOW : LOGIN_FLOW;
  const currentIndex = flow.steps.findIndex((s) => s.step === currentStep);
  
  if (currentIndex >= 0 && currentIndex < flow.steps.length - 1) {
    return flow.steps[currentIndex + 1];
  }
  
  return null;
};

/**
 * Get the previous step in a flow
 * @param {string} currentStep - Current step identifier
 * @param {string} flowId - Flow identifier
 * @returns {Object|null} Previous step configuration
 */
export const getPreviousStep = (currentStep, flowId = 'application') => {
  const flow = flowId === 'application' ? APPLICATION_FLOW : LOGIN_FLOW;
  const currentIndex = flow.steps.findIndex((s) => s.step === currentStep);
  
  if (currentIndex > 0) {
    return flow.steps[currentIndex - 1];
  }
  
  return null;
};

/**
 * Calculate progress percentage through a flow
 * @param {string} currentStep - Current step identifier
 * @param {string} flowId - Flow identifier
 * @returns {number} Progress percentage (0-100)
 */
export const getFlowProgress = (currentStep, flowId = 'application') => {
  const flow = flowId === 'application' ? APPLICATION_FLOW : LOGIN_FLOW;
  const currentIndex = flow.steps.findIndex((s) => s.step === currentStep);
  
  if (currentIndex < 0) return 0;
  
  return Math.round(((currentIndex + 1) / flow.steps.length) * 100);
};

export default {
  LOGIN_FLOW,
  APPLICATION_FLOW,
  LOGOUT_FLOW,
  getStepByRoute,
  getNextStep,
  getPreviousStep,
  getFlowProgress
};
```

### Task 10.2: StepProgress Component

```javascript
// src/components/navigation/StepProgress/StepProgress.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { useSelector } from 'react-redux';
import { useLocation } from 'react-router-dom';
import { useResponsive } from 'ui-lib';
import { selectNavigationSlice } from '@store/slices/navigationSlice';
import { APPLICATION_FLOW, getFlowProgress } from '@utils/navigationFlows';
import './StepProgress.scss';

/**
 * StepProgress - Visual progress indicator for multi-step workflows
 * Shows current step, completed steps, and remaining steps
 */
const StepProgress = ({ className }) => {
  const location = useLocation();
  const { isMobile } = useResponsive();
  const { currentStep, completedSteps } = useSelector(selectNavigationSlice);

  const { steps } = APPLICATION_FLOW;
  const progress = getFlowProgress(currentStep);

  // Don't show on confirmation page
  if (currentStep === 'confirmation') {
    return null;
  }

  const getStepStatus = (step) => {
    if (completedSteps.includes(step.step)) {
      return 'completed';
    }
    if (step.step === currentStep) {
      return 'current';
    }
    return 'pending';
  };

  // Mobile: Show compact progress bar
  if (isMobile) {
    return (
      <div className={`step-progress step-progress--mobile ${className || ''}`.trim()}>
        <div className="step-progress__bar">
          <div 
            className="step-progress__fill" 
            style={{ width: `${progress}%` }}
            role="progressbar"
            aria-valuenow={progress}
            aria-valuemin="0"
            aria-valuemax="100"
          />
        </div>
        <span className="step-progress__label">
          Step {steps.findIndex((s) => s.step === currentStep) + 1} of {steps.length - 1}
        </span>
      </div>
    );
  }

  // Desktop: Show full step indicators
  return (
    <nav 
      className={`step-progress step-progress--desktop ${className || ''}`.trim()}
      aria-label="Progress"
    >
      <ol className="step-progress__list">
        {steps.filter((s) => !s.isFinal).map((step, index) => {
          const status = getStepStatus(step);
          
          return (
            <li 
              key={step.step}
              className={`step-progress__item step-progress__item--${status}`}
            >
              <div className="step-progress__indicator">
                {status === 'completed' ? (
                  <svg className="step-progress__check" viewBox="0 0 24 24">
                    <path d="M9 16.17L4.83 12l-1.42 1.41L9 19 21 7l-1.41-1.41z" />
                  </svg>
                ) : (
                  <span className="step-progress__number">{index + 1}</span>
                )}
              </div>
              
              <span className="step-progress__title">
                {step.shortTitle || step.title}
              </span>
              
              {index < steps.length - 2 && (
                <div className={`step-progress__connector step-progress__connector--${
                  completedSteps.includes(step.step) ? 'completed' : 'pending'
                }`} />
              )}
            </li>
          );
        })}
      </ol>
    </nav>
  );
};

StepProgress.propTypes = {
  className: PropTypes.string
};

StepProgress.defaultProps = {
  className: ''
};

export default StepProgress;
```

```scss
// src/components/navigation/StepProgress/StepProgress.scss
.step-progress {
  &--mobile {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-2);
    padding: var(--spacing-4);
    background: var(--color-surface);
    border-bottom: 1px solid var(--color-border-light);
  }

  &__bar {
    height: 4px;
    background: var(--color-border-light);
    border-radius: var(--border-radius-full);
    overflow: hidden;
  }

  &__fill {
    height: 100%;
    background: var(--color-primary);
    transition: width 0.3s ease;
  }

  &__label {
    font-size: var(--font-size-xs);
    color: var(--color-text-secondary);
    text-align: center;
  }

  &--desktop {
    padding: var(--spacing-4) 0;
  }

  &__list {
    display: flex;
    justify-content: center;
    align-items: flex-start;
    list-style: none;
    margin: 0;
    padding: 0;
    gap: 0;
  }

  &__item {
    display: flex;
    flex-direction: column;
    align-items: center;
    position: relative;
    flex: 1;
    max-width: 150px;

    &--completed {
      .step-progress__indicator {
        background: var(--color-success);
        border-color: var(--color-success);
        color: white;
      }

      .step-progress__title {
        color: var(--color-text-primary);
      }
    }

    &--current {
      .step-progress__indicator {
        background: var(--color-primary);
        border-color: var(--color-primary);
        color: white;
      }

      .step-progress__title {
        color: var(--color-primary);
        font-weight: var(--font-weight-semibold);
      }
    }

    &--pending {
      .step-progress__indicator {
        background: var(--color-surface);
        border-color: var(--color-border);
        color: var(--color-text-tertiary);
      }

      .step-progress__title {
        color: var(--color-text-tertiary);
      }
    }
  }

  &__indicator {
    width: 32px;
    height: 32px;
    border-radius: 50%;
    border: 2px solid;
    display: flex;
    align-items: center;
    justify-content: center;
    margin-bottom: var(--spacing-2);
    transition: all 0.2s ease;
  }

  &__check {
    width: 16px;
    height: 16px;
    fill: currentColor;
  }

  &__number {
    font-size: var(--font-size-sm);
    font-weight: var(--font-weight-medium);
  }

  &__title {
    font-size: var(--font-size-xs);
    text-align: center;
    transition: color 0.2s ease;
  }

  &__connector {
    position: absolute;
    top: 16px;
    left: calc(50% + 20px);
    right: calc(-50% + 20px);
    height: 2px;
    background: var(--color-border-light);

    &--completed {
      background: var(--color-success);
    }
  }
}
```

### Task 10.3: Navigation Guards

```javascript
// src/hooks/useNavigationGuard.js
import { useEffect, useCallback } from 'react';
import { useSelector } from 'react-redux';
import { useNavigate, useLocation } from 'react-router-dom';
import { selectAuthSlice } from '@store/slices/authSlice';
import { selectNavigationSlice } from '@store/slices/navigationSlice';
import { getStepByRoute, APPLICATION_FLOW } from '@utils/navigationFlows';
import { ROUTES } from '@utils/constants';

/**
 * Custom hook for navigation guards
 * Handles authentication and step completion requirements
 */
const useNavigationGuard = () => {
  const navigate = useNavigate();
  const location = useLocation();
  const { isAuthenticated } = useSelector(selectAuthSlice);
  const { completedSteps, currentStep } = useSelector(selectNavigationSlice);

  // Check if user can access the current route
  const canAccessRoute = useCallback((route) => {
    // Public routes (login)
    if (route === ROUTES.LOGIN) {
      return !isAuthenticated;
    }

    // All other routes require authentication
    if (!isAuthenticated) {
      return false;
    }

    // Dashboard is always accessible when authenticated
    if (route === ROUTES.DASHBOARD) {
      return true;
    }

    // Check step-based access for application flow
    const stepConfig = getStepByRoute(route);
    if (stepConfig && stepConfig.flow.id === 'application') {
      const stepIndex = APPLICATION_FLOW.steps.findIndex(
        (s) => s.step === stepConfig.step
      );

      // First step is always accessible
      if (stepIndex === 0) {
        return true;
      }

      // Previous step must be completed
      const previousStep = APPLICATION_FLOW.steps[stepIndex - 1];
      return completedSteps.includes(previousStep.step);
    }

    return true;
  }, [isAuthenticated, completedSteps]);

  // Get redirect route for unauthorized access
  const getRedirectRoute = useCallback((route) => {
    if (!isAuthenticated) {
      return ROUTES.LOGIN;
    }

    const stepConfig = getStepByRoute(route);
    if (stepConfig && stepConfig.flow.id === 'application') {
      // Find the last completed step and redirect to the next one
      const steps = APPLICATION_FLOW.steps;
      
      for (let i = steps.length - 1; i >= 0; i--) {
        if (completedSteps.includes(steps[i].step)) {
          // Return the next step's route
          if (i < steps.length - 1) {
            return steps[i + 1].route;
          }
        }
      }

      // No steps completed, go to first step
      return steps[0].route;
    }

    return ROUTES.DASHBOARD;
  }, [isAuthenticated, completedSteps]);

  // Effect to check access on route change
  useEffect(() => {
    const currentPath = location.pathname;
    
    if (!canAccessRoute(currentPath)) {
      const redirectTo = getRedirectRoute(currentPath);
      navigate(redirectTo, { replace: true });
    }
  }, [location.pathname, canAccessRoute, getRedirectRoute, navigate]);

  // Prompt user before leaving with unsaved changes
  const confirmNavigation = useCallback((hasUnsavedChanges, targetRoute) => {
    if (hasUnsavedChanges) {
      return window.confirm(
        'You have unsaved changes. Are you sure you want to leave?'
      );
    }
    return true;
  }, []);

  return {
    canAccessRoute,
    getRedirectRoute,
    confirmNavigation
  };
};

export default useNavigationGuard;
```

### Task 10.4: Protected Route Component

```javascript
// src/components/navigation/ProtectedRoute/ProtectedRoute.jsx
import React from 'react';
import PropTypes from 'prop-types';
import { Navigate, useLocation } from 'react-router-dom';
import { useSelector } from 'react-redux';
import { selectAuthSlice } from '@store/slices/authSlice';
import { selectNavigationSlice } from '@store/slices/navigationSlice';
import { ROUTES } from '@utils/constants';
import { APPLICATION_FLOW, getStepByRoute } from '@utils/navigationFlows';

/**
 * ProtectedRoute - Route wrapper for authentication and step guards
 * Redirects to login or appropriate step if access is denied
 */
const ProtectedRoute = ({ 
  children, 
  requireAuth,
  requireStep,
  redirectTo 
}) => {
  const location = useLocation();
  const { isAuthenticated, isLoading: authLoading } = useSelector(selectAuthSlice);
  const { completedSteps } = useSelector(selectNavigationSlice);

  // Show nothing while checking auth status
  if (authLoading) {
    return (
      <div className="protected-route__loading">
        Loading...
      </div>
    );
  }

  // Check authentication
  if (requireAuth && !isAuthenticated) {
    return (
      <Navigate 
        to={ROUTES.LOGIN} 
        state={{ from: location.pathname }}
        replace 
      />
    );
  }

  // Redirect authenticated users away from login
  if (!requireAuth && isAuthenticated && location.pathname === ROUTES.LOGIN) {
    return <Navigate to={ROUTES.DASHBOARD} replace />;
  }

  // Check step requirements
  if (requireStep && isAuthenticated) {
    const stepConfig = getStepByRoute(location.pathname);
    
    if (stepConfig && stepConfig.flow.id === 'application') {
      const stepIndex = APPLICATION_FLOW.steps.findIndex(
        (s) => s.step === stepConfig.step
      );

      // First step is always accessible
      if (stepIndex > 0) {
        const previousStep = APPLICATION_FLOW.steps[stepIndex - 1];
        
        if (!completedSteps.includes(previousStep.step)) {
          // Find last completed step
          let redirectRoute = APPLICATION_FLOW.steps[0].route;
          
          for (let i = stepIndex - 1; i >= 0; i--) {
            if (i === 0 || completedSteps.includes(APPLICATION_FLOW.steps[i - 1].step)) {
              redirectRoute = APPLICATION_FLOW.steps[i].route;
              break;
            }
          }

          return <Navigate to={redirectRoute} replace />;
        }
      }
    }
  }

  return children;
};

ProtectedRoute.propTypes = {
  children: PropTypes.node.isRequired,
  requireAuth: PropTypes.bool,
  requireStep: PropTypes.bool,
  redirectTo: PropTypes.string
};

ProtectedRoute.defaultProps = {
  requireAuth: true,
  requireStep: true,
  redirectTo: ROUTES.LOGIN
};

export default ProtectedRoute;
```

### Task 10.5: Navigation Hooks

```javascript
// src/hooks/useFlowNavigation.js
import { useCallback } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import { useNavigate, useParams } from 'react-router-dom';
import { 
  setCurrentStep, 
  addCompletedStep,
  setNextStep as setNextStepAction,
  setPrevStep as setPrevStepAction,
  selectNavigationSlice 
} from '@store/slices/navigationSlice';
import { 
  APPLICATION_FLOW, 
  getNextStep as getNextStepUtil, 
  getPreviousStep as getPrevStepUtil 
} from '@utils/navigationFlows';

/**
 * Custom hook for managing flow-based navigation
 * Provides methods to navigate between steps and track progress
 */
const useFlowNavigation = () => {
  const dispatch = useDispatch();
  const navigate = useNavigate();
  const { taskId } = useParams();
  const { currentStep, completedSteps } = useSelector(selectNavigationSlice);

  // Navigate to next step
  const goToNextStep = useCallback(() => {
    const nextStep = getNextStepUtil(currentStep);
    
    if (nextStep) {
      // Mark current step as completed
      dispatch(addCompletedStep(currentStep));
      dispatch(setNextStepAction());
      
      // Build route with taskId if present
      const route = taskId 
        ? `${nextStep.route}/${taskId}` 
        : nextStep.route;
      
      navigate(route);
    }
  }, [currentStep, dispatch, navigate, taskId]);

  // Navigate to previous step
  const goToPreviousStep = useCallback(() => {
    const prevStep = getPrevStepUtil(currentStep);
    
    if (prevStep) {
      dispatch(setPrevStepAction());
      
      const route = taskId 
        ? `${prevStep.route}/${taskId}` 
        : prevStep.route;
      
      navigate(route);
    }
  }, [currentStep, dispatch, navigate, taskId]);

  // Navigate to specific step
  const goToStep = useCallback((stepId) => {
    const step = APPLICATION_FLOW.steps.find((s) => s.step === stepId);
    
    if (step) {
      dispatch(setCurrentStep(stepId));
      
      const route = taskId 
        ? `${step.route}/${taskId}` 
        : step.route;
      
      navigate(route);
    }
  }, [dispatch, navigate, taskId]);

  // Check if can go to next step
  const canGoNext = useCallback(() => {
    return getNextStepUtil(currentStep) !== null;
  }, [currentStep]);

  // Check if can go to previous step
  const canGoPrevious = useCallback(() => {
    const prevStep = getPrevStepUtil(currentStep);
    return prevStep !== null && prevStep.canGoBack !== false;
  }, [currentStep]);

  // Get current step info
  const getCurrentStepInfo = useCallback(() => {
    return APPLICATION_FLOW.steps.find((s) => s.step === currentStep);
  }, [currentStep]);

  // Get progress info
  const getProgress = useCallback(() => {
    const totalSteps = APPLICATION_FLOW.steps.filter((s) => !s.isFinal).length;
    const currentIndex = APPLICATION_FLOW.steps.findIndex((s) => s.step === currentStep);
    
    return {
      current: currentIndex + 1,
      total: totalSteps,
      percentage: Math.round(((currentIndex + 1) / totalSteps) * 100),
      isComplete: currentStep === 'confirmation'
    };
  }, [currentStep]);

  return {
    currentStep,
    completedSteps,
    goToNextStep,
    goToPreviousStep,
    goToStep,
    canGoNext,
    canGoPrevious,
    getCurrentStepInfo,
    getProgress
  };
};

export default useFlowNavigation;
```

---

*Continue to Part 11: Redux Saga Implementations...*

---

## Part 11: Redux Saga Implementations

### Task 11.1: Root Saga Configuration

```javascript
// src/store/sagas/index.js
import { all, fork } from 'redux-saga/effects';
import authSaga from './authSaga';
import tasksSaga from './tasksSaga';
import formsSaga from './formsSaga';
import uploadSaga from './uploadSaga';

/**
 * Root saga that combines all individual sagas
 * Uses fork to run sagas in parallel without blocking
 */
export default function* rootSaga() {
  yield all([
    fork(authSaga),
    fork(tasksSaga),
    fork(formsSaga),
    fork(uploadSaga)
  ]);
}
```

### Task 11.2: Auth Saga (Login/Logout)

```javascript
// src/store/sagas/authSaga.js
import { 
  call, 
  put, 
  takeLatest, 
  delay,
  select 
} from 'redux-saga/effects';
import { 
  loginRequest, 
  loginSuccess, 
  loginFailure,
  logoutRequest,
  logoutSuccess,
  logoutFailure,
  refreshTokenRequest,
  refreshTokenSuccess,
  refreshTokenFailure
} from '../slices/authSlice';
import { resetNavigation } from '../slices/navigationSlice';
import { resetForms } from '../slices/formsSlice';
import { resetTasks } from '../slices/tasksSlice';
import apiClient from '@utils/apiClient';
import { 
  setAuthToken, 
  removeAuthToken, 
  getRefreshToken,
  setRefreshToken,
  removeRefreshToken 
} from '@utils/tokenStorage';

/**
 * Login saga - handles user authentication
 * @param {Object} action - Redux action with credentials payload
 */
function* handleLogin(action) {
  try {
    const { username, password } = action.payload;

    // Call login API
    const response = yield call(apiClient.post, '/auth/login', {
      username,
      password
    });

    const { accessToken, refreshToken, user } = response.data;

    // Store tokens
    yield call(setAuthToken, accessToken);
    yield call(setRefreshToken, refreshToken);

    // Dispatch success action
    yield put(loginSuccess({ user, accessToken }));

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      'Login failed. Please check your credentials and try again.';
    
    yield put(loginFailure(errorMessage));
  }
}

/**
 * Logout saga - handles user logout
 * Clears all auth data and resets application state
 */
function* handleLogout() {
  try {
    // Call logout API (optional - invalidate token on server)
    try {
      yield call(apiClient.post, '/auth/logout');
    } catch (apiError) {
      // Continue with logout even if API call fails
      console.warn('Logout API call failed:', apiError);
    }

    // Clear tokens
    yield call(removeAuthToken);
    yield call(removeRefreshToken);

    // Reset all application state
    yield put(resetNavigation());
    yield put(resetForms());
    yield put(resetTasks());

    // Dispatch success
    yield put(logoutSuccess());

  } catch (error) {
    yield put(logoutFailure(error.message));
  }
}

/**
 * Refresh token saga - handles token refresh
 * Called when access token expires
 */
function* handleRefreshToken() {
  try {
    const refreshToken = yield call(getRefreshToken);

    if (!refreshToken) {
      throw new Error('No refresh token available');
    }

    const response = yield call(apiClient.post, '/auth/refresh', {
      refreshToken
    });

    const { accessToken, refreshToken: newRefreshToken } = response.data;

    // Update tokens
    yield call(setAuthToken, accessToken);
    if (newRefreshToken) {
      yield call(setRefreshToken, newRefreshToken);
    }

    yield put(refreshTokenSuccess({ accessToken }));

  } catch (error) {
    // Refresh failed - force logout
    yield call(removeAuthToken);
    yield call(removeRefreshToken);
    
    yield put(refreshTokenFailure(error.message));
    yield put(logoutSuccess());
  }
}

/**
 * Auth saga watcher
 * Listens for auth-related actions and delegates to handlers
 */
export default function* authSaga() {
  yield takeLatest(loginRequest.type, handleLogin);
  yield takeLatest(logoutRequest.type, handleLogout);
  yield takeLatest(refreshTokenRequest.type, handleRefreshToken);
}
```

### Task 11.3: Tasks Saga (GetTaskDetails)

```javascript
// src/store/sagas/tasksSaga.js
import { 
  call, 
  put, 
  takeLatest, 
  takeEvery,
  select 
} from 'redux-saga/effects';
import {
  fetchTasksRequest,
  fetchTasksSuccess,
  fetchTasksFailure,
  fetchTaskDetailsRequest,
  fetchTaskDetailsSuccess,
  fetchTaskDetailsFailure,
  updateTaskStatusRequest,
  updateTaskStatusSuccess,
  updateTaskStatusFailure,
  selectTasksSlice
} from '../slices/tasksSlice';
import apiClient from '@utils/apiClient';

/**
 * Fetch all tasks saga
 * Retrieves the list of tasks for the current user
 */
function* handleFetchTasks() {
  try {
    const response = yield call(apiClient.get, '/tasks');

    const tasks = response.data.tasks || response.data;

    yield put(fetchTasksSuccess(tasks));

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      'Failed to load tasks. Please try again.';
    
    yield put(fetchTasksFailure(errorMessage));
  }
}

/**
 * Fetch task details saga
 * Retrieves detailed information for a specific task
 * @param {Object} action - Action with taskId payload
 */
function* handleFetchTaskDetails(action) {
  try {
    const { taskId } = action.payload;

    const response = yield call(apiClient.get, `/tasks/${taskId}`);

    const taskDetails = response.data;

    yield put(fetchTaskDetailsSuccess({ taskId, details: taskDetails }));

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      'Failed to load task details. Please try again.';
    
    yield put(fetchTaskDetailsFailure({ 
      taskId: action.payload.taskId, 
      error: errorMessage 
    }));
  }
}

/**
 * Update task status saga
 * Updates the status of a task (e.g., mark as complete)
 * @param {Object} action - Action with taskId and status payload
 */
function* handleUpdateTaskStatus(action) {
  try {
    const { taskId, status } = action.payload;

    const response = yield call(apiClient.patch, `/tasks/${taskId}/status`, {
      status
    });

    const updatedTask = response.data;

    yield put(updateTaskStatusSuccess({ taskId, task: updatedTask }));

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      'Failed to update task status. Please try again.';
    
    yield put(updateTaskStatusFailure({ 
      taskId: action.payload.taskId, 
      error: errorMessage 
    }));
  }
}

/**
 * Tasks saga watcher
 * Listens for task-related actions and delegates to handlers
 */
export default function* tasksSaga() {
  yield takeLatest(fetchTasksRequest.type, handleFetchTasks);
  yield takeEvery(fetchTaskDetailsRequest.type, handleFetchTaskDetails);
  yield takeLatest(updateTaskStatusRequest.type, handleUpdateTaskStatus);
}
```

### Task 11.4: Forms Saga (GetFormData/PostFormData)

```javascript
// src/store/sagas/formsSaga.js
import { 
  call, 
  put, 
  takeLatest, 
  takeEvery,
  select,
  all 
} from 'redux-saga/effects';
import {
  fetchFormDataRequest,
  fetchFormDataSuccess,
  fetchFormDataFailure,
  submitFormDataRequest,
  submitFormDataSuccess,
  submitFormDataFailure,
  saveFormDraftRequest,
  saveFormDraftSuccess,
  saveFormDraftFailure,
  selectFormsSlice
} from '../slices/formsSlice';
import { addCompletedStep } from '../slices/navigationSlice';
import apiClient from '@utils/apiClient';

/**
 * Fetch form data saga
 * Retrieves saved/draft form data for a specific form
 * @param {Object} action - Action with taskId and formId payload
 */
function* handleFetchFormData(action) {
  try {
    const { taskId, formId } = action.payload;

    const response = yield call(
      apiClient.get, 
      `/forms/${taskId}/${formId}`
    );

    const formData = response.data;

    yield put(fetchFormDataSuccess({ 
      formId, 
      data: formData 
    }));

  } catch (error) {
    // 404 is acceptable - means no saved data exists
    if (error.response?.status === 404) {
      yield put(fetchFormDataSuccess({ 
        formId: action.payload.formId, 
        data: null 
      }));
      return;
    }

    const errorMessage = error.response?.data?.message || 
      'Failed to load form data. Please try again.';
    
    yield put(fetchFormDataFailure({ 
      formId: action.payload.formId, 
      error: errorMessage 
    }));
  }
}

/**
 * Submit form data saga
 * Saves form data to the server and marks step as complete
 * @param {Object} action - Action with taskId, formId, data, and onSuccess payload
 */
function* handleSubmitFormData(action) {
  try {
    const { taskId, formId, data, onSuccess } = action.payload;

    // Validate data before submission
    if (!data || Object.keys(data).length === 0) {
      throw new Error('Form data is empty');
    }

    const response = yield call(
      apiClient.post, 
      `/forms/${taskId}/${formId}`,
      data
    );

    const savedData = response.data;

    yield put(submitFormDataSuccess({ 
      formId, 
      data: savedData,
      submittedAt: new Date().toISOString()
    }));

    // Mark the corresponding step as completed
    const stepMapping = {
      'entity_and_individual': 'entity_and_individual',
      'control_individual': 'control_individual',
      'beneficial_owner': 'beneficial_owner',
      'upload_documents': 'upload_documents',
      'esign': 'esign'
    };

    const stepId = stepMapping[formId];
    if (stepId) {
      yield put(addCompletedStep(stepId));
    }

    // Call success callback if provided
    if (onSuccess && typeof onSuccess === 'function') {
      yield call(onSuccess);
    }

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      error.message || 
      'Failed to save form data. Please try again.';
    
    yield put(submitFormDataFailure({ 
      formId: action.payload.formId, 
      error: errorMessage 
    }));
  }
}

/**
 * Save form draft saga
 * Saves form data as a draft without marking step complete
 * @param {Object} action - Action with taskId, formId, and data payload
 */
function* handleSaveFormDraft(action) {
  try {
    const { taskId, formId, data } = action.payload;

    const response = yield call(
      apiClient.put, 
      `/forms/${taskId}/${formId}/draft`,
      data
    );

    const savedData = response.data;

    yield put(saveFormDraftSuccess({ 
      formId, 
      data: savedData 
    }));

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      'Failed to save draft. Please try again.';
    
    yield put(saveFormDraftFailure({ 
      formId: action.payload.formId, 
      error: errorMessage 
    }));
  }
}

/**
 * Forms saga watcher
 * Listens for form-related actions and delegates to handlers
 */
export default function* formsSaga() {
  yield takeLatest(fetchFormDataRequest.type, handleFetchFormData);
  yield takeEvery(submitFormDataRequest.type, handleSubmitFormData);
  yield takeLatest(saveFormDraftRequest.type, handleSaveFormDraft);
}
```

### Task 11.5: Upload Saga (UploadFile/GetUploadedFilesInfo)

```javascript
// src/store/sagas/uploadSaga.js
import { 
  call, 
  put, 
  takeLatest, 
  takeEvery,
  all 
} from 'redux-saga/effects';
import {
  uploadFileRequest,
  uploadFileSuccess,
  uploadFileFailure,
  uploadFileProgress,
  fetchUploadedFilesRequest,
  fetchUploadedFilesSuccess,
  fetchUploadedFilesFailure,
  deleteFileRequest,
  deleteFileSuccess,
  deleteFileFailure
} from '../slices/formsSlice';
import apiClient from '@utils/apiClient';
import { MAX_FILE_SIZE, ALLOWED_FILE_TYPES } from '@utils/constants';

/**
 * Upload file saga
 * Handles file upload with progress tracking
 * @param {Object} action - Action with taskId and file payload
 */
function* handleUploadFile(action) {
  try {
    const { taskId, file, onProgress } = action.payload;

    // Validate file
    if (file.size > MAX_FILE_SIZE) {
      throw new Error(`File exceeds maximum size of ${MAX_FILE_SIZE / 1024 / 1024}MB`);
    }

    if (!ALLOWED_FILE_TYPES.includes(file.type)) {
      throw new Error('File type not allowed');
    }

    // Create form data
    const formData = new FormData();
    formData.append('file', file);
    formData.append('taskId', taskId);

    // Upload with progress
    const response = yield call(
      apiClient.post,
      `/files/upload/${taskId}`,
      formData,
      {
        headers: {
          'Content-Type': 'multipart/form-data'
        },
        onUploadProgress: (progressEvent) => {
          const progress = Math.round(
            (progressEvent.loaded * 100) / progressEvent.total
          );
          
          // Dispatch progress action if callback provided
          if (onProgress) {
            onProgress(progress);
          }
        }
      }
    );

    const uploadedFile = response.data;

    yield put(uploadFileSuccess({ 
      taskId,
      file: {
        id: uploadedFile.id,
        name: file.name,
        size: file.size,
        type: file.type,
        url: uploadedFile.url,
        uploadedAt: new Date().toISOString()
      }
    }));

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      error.message || 
      'Failed to upload file. Please try again.';
    
    yield put(uploadFileFailure({ 
      fileName: action.payload.file.name,
      error: errorMessage 
    }));
  }
}

/**
 * Fetch uploaded files saga
 * Retrieves list of files already uploaded for a task
 * @param {Object} action - Action with taskId payload
 */
function* handleFetchUploadedFiles(action) {
  try {
    const { taskId } = action.payload;

    const response = yield call(apiClient.get, `/files/${taskId}`);

    const files = response.data.files || response.data || [];

    yield put(fetchUploadedFilesSuccess({ 
      taskId,
      files 
    }));

  } catch (error) {
    // 404 is acceptable - means no files uploaded yet
    if (error.response?.status === 404) {
      yield put(fetchUploadedFilesSuccess({ 
        taskId: action.payload.taskId,
        files: [] 
      }));
      return;
    }

    const errorMessage = error.response?.data?.message || 
      'Failed to load uploaded files. Please try again.';
    
    yield put(fetchUploadedFilesFailure({ 
      taskId: action.payload.taskId,
      error: errorMessage 
    }));
  }
}

/**
 * Delete file saga
 * Removes a previously uploaded file
 * @param {Object} action - Action with taskId and fileId payload
 */
function* handleDeleteFile(action) {
  try {
    const { taskId, fileId } = action.payload;

    yield call(apiClient.delete, `/files/${taskId}/${fileId}`);

    yield put(deleteFileSuccess({ taskId, fileId }));

  } catch (error) {
    const errorMessage = error.response?.data?.message || 
      'Failed to delete file. Please try again.';
    
    yield put(deleteFileFailure({ 
      fileId: action.payload.fileId,
      error: errorMessage 
    }));
  }
}

/**
 * Upload saga watcher
 * Listens for upload-related actions and delegates to handlers
 */
export default function* uploadSaga() {
  yield takeEvery(uploadFileRequest.type, handleUploadFile);
  yield takeLatest(fetchUploadedFilesRequest.type, handleFetchUploadedFiles);
  yield takeEvery(deleteFileRequest.type, handleDeleteFile);
}
```

### Task 11.6: API Client Configuration

```javascript
// src/utils/apiClient.js
import axios from 'axios';
import { 
  getAuthToken, 
  getRefreshToken, 
  setAuthToken,
  removeAuthToken 
} from './tokenStorage';
import { API_BASE_URL, API_TIMEOUT } from './constants';

/**
 * Axios API client with interceptors for auth handling
 */
const apiClient = axios.create({
  baseURL: API_BASE_URL,
  timeout: API_TIMEOUT,
  headers: {
    'Content-Type': 'application/json'
  }
});

// Request interceptor - add auth token to requests
apiClient.interceptors.request.use(
  (config) => {
    const token = getAuthToken();
    
    if (token) {
      config.headers.Authorization = `Bearer ${token}`;
    }
    
    return config;
  },
  (error) => {
    return Promise.reject(error);
  }
);

// Response interceptor - handle token refresh and errors
apiClient.interceptors.response.use(
  (response) => response,
  async (error) => {
    const originalRequest = error.config;

    // If 401 and not already retrying, attempt token refresh
    if (
      error.response?.status === 401 && 
      !originalRequest._retry &&
      !originalRequest.url.includes('/auth/login') &&
      !originalRequest.url.includes('/auth/refresh')
    ) {
      originalRequest._retry = true;

      try {
        const refreshToken = getRefreshToken();
        
        if (refreshToken) {
          const response = await axios.post(
            `${API_BASE_URL}/auth/refresh`,
            { refreshToken }
          );

          const { accessToken } = response.data;
          setAuthToken(accessToken);

          // Retry original request with new token
          originalRequest.headers.Authorization = `Bearer ${accessToken}`;
          return apiClient(originalRequest);
        }
      } catch (refreshError) {
        // Refresh failed - clear tokens and redirect to login
        removeAuthToken();
        window.location.href = '/login';
        return Promise.reject(refreshError);
      }
    }

    return Promise.reject(error);
  }
);

export default apiClient;
```

---

*Continue to Part 12: Utility Functions...*

---

## Part 12: Utility Functions

### Task 12.1: Constants and Enums

```javascript
// src/utils/constants.js

/**
 * Application Routes
 */
export const ROUTES = {
  LOGIN: '/login',
  DASHBOARD: '/dashboard',
  ENTITY_AND_INDIVIDUAL: '/entity-individual',
  CONTROL_INDIVIDUAL: '/control-individual',
  BENEFICIAL_OWNER: '/beneficial-owner',
  UPLOAD_DOCUMENTS: '/upload-documents',
  ESIGN: '/esign',
  CONFIRMATION: '/confirmation',
  TASK_DETAILS: '/task'
};

/**
 * Navigation Steps
 */
export const STEPS = {
  LOGIN: 'login',
  DASHBOARD: 'dashboard',
  ENTITY_AND_INDIVIDUAL: 'entity_and_individual',
  CONTROL_INDIVIDUAL: 'control_individual',
  BENEFICIAL_OWNER: 'beneficial_owner',
  UPLOAD_DOCUMENTS: 'upload_documents',
  ESIGN: 'esign',
  CONFIRMATION: 'confirmation'
};

/**
 * Form IDs
 */
export const FORM_IDS = {
  ENTITY_AND_INDIVIDUAL: 'entity_and_individual',
  CONTROL_INDIVIDUAL: 'control_individual',
  BENEFICIAL_OWNER: 'beneficial_owner',
  UPLOAD_DOCUMENTS: 'upload_documents',
  ESIGN: 'esign'
};

/**
 * Validation Rules
 */
export const VALIDATION_RULES = {
  FIRST_NAME: { min: 1, max: 50 },
  MIDDLE_NAME: { min: 0, max: 1 },
  LAST_NAME: { min: 1, max: 50 },
  ADDRESS_LINE: { min: 1, max: 100 },
  CITY: { min: 1, max: 50 },
  ZIPCODE: { min: 5, max: 10 },
  SSN: { min: 9, max: 11 },
  EIN: { min: 9, max: 10 },
  GOVT_ID: { min: 5, max: 50 },
  PHONE: { min: 10, max: 15 },
  EMAIL: { min: 5, max: 100 },
  PASSWORD: { min: 8, max: 128 },
  USERNAME: { min: 3, max: 50 }
};

/**
 * API Configuration
 */
export const API_BASE_URL = process.env.REACT_APP_API_URL || '/api';
export const API_TIMEOUT = 30000;

/**
 * File Upload Configuration
 */
export const MAX_FILE_SIZE = 10 * 1024 * 1024; // 10MB
export const ALLOWED_FILE_TYPES = [
  'application/pdf',
  'image/jpeg',
  'image/png',
  'image/jpg'
];

/**
 * US States
 */
export const US_STATES = {
  AL: 'Alabama',
  AK: 'Alaska',
  AZ: 'Arizona',
  AR: 'Arkansas',
  CA: 'California',
  CO: 'Colorado',
  CT: 'Connecticut',
  DE: 'Delaware',
  FL: 'Florida',
  GA: 'Georgia',
  HI: 'Hawaii',
  ID: 'Idaho',
  IL: 'Illinois',
  IN: 'Indiana',
  IA: 'Iowa',
  KS: 'Kansas',
  KY: 'Kentucky',
  LA: 'Louisiana',
  ME: 'Maine',
  MD: 'Maryland',
  MA: 'Massachusetts',
  MI: 'Michigan',
  MN: 'Minnesota',
  MS: 'Mississippi',
  MO: 'Missouri',
  MT: 'Montana',
  NE: 'Nebraska',
  NV: 'Nevada',
  NH: 'New Hampshire',
  NJ: 'New Jersey',
  NM: 'New Mexico',
  NY: 'New York',
  NC: 'North Carolina',
  ND: 'North Dakota',
  OH: 'Ohio',
  OK: 'Oklahoma',
  OR: 'Oregon',
  PA: 'Pennsylvania',
  RI: 'Rhode Island',
  SC: 'South Carolina',
  SD: 'South Dakota',
  TN: 'Tennessee',
  TX: 'Texas',
  UT: 'Utah',
  VT: 'Vermont',
  VA: 'Virginia',
  WA: 'Washington',
  WV: 'West Virginia',
  WI: 'Wisconsin',
  WY: 'Wyoming'
};

/**
 * Countries (subset for demo)
 */
export const COUNTRIES = {
  US: 'United States',
  CA: 'Canada',
  MX: 'Mexico',
  GB: 'United Kingdom',
  DE: 'Germany',
  FR: 'France',
  JP: 'Japan',
  CN: 'China',
  IN: 'India',
  BR: 'Brazil',
  AU: 'Australia'
};
```

### Task 12.2: Enums

```javascript
// src/utils/enums.js

/**
 * Task Status
 */
export const TASK_STATUS = {
  PENDING: 'pending',
  IN_PROGRESS: 'in_progress',
  REVIEW: 'review',
  COMPLETED: 'completed',
  CANCELLED: 'cancelled'
};

/**
 * Task Priority
 */
export const TASK_PRIORITY = {
  LOW: 'low',
  MEDIUM: 'medium',
  HIGH: 'high',
  URGENT: 'urgent'
};

/**
 * Entity Types
 */
export const ENTITY_TYPES = {
  LLC: 'Limited Liability Company (LLC)',
  CORPORATION: 'Corporation',
  PARTNERSHIP: 'Partnership',
  SOLE_PROPRIETORSHIP: 'Sole Proprietorship',
  NON_PROFIT: 'Non-Profit Organization',
  TRUST: 'Trust',
  ESTATE: 'Estate',
  GOVERNMENT: 'Government Entity'
};

/**
 * Entity Titles (Individual's role at entity)
 */
export const ENTITY_TITLES = {
  CEO: 'Chief Executive Officer (CEO)',
  CFO: 'Chief Financial Officer (CFO)',
  COO: 'Chief Operating Officer (COO)',
  PRESIDENT: 'President',
  VICE_PRESIDENT: 'Vice President',
  TREASURER: 'Treasurer',
  SECRETARY: 'Secretary',
  DIRECTOR: 'Director',
  MANAGER: 'Manager',
  MEMBER: 'Member',
  PARTNER: 'Partner',
  OWNER: 'Owner',
  TRUSTEE: 'Trustee',
  OTHER: 'Other'
};

/**
 * Identity Options (for identity verification)
 */
export const IDENTITY_OPTIONS = {
  SSN: 'I have a US Social Security Number (SSN)',
  EIN: 'I have an Employer Identification Number (EIN)',
  OTHER: 'I have a Government-issued ID from another country'
};

/**
 * Beneficial Owner Options
 */
export const BENEFICIAL_OWNER_OPTIONS = {
  SELF: 'I am the sole Beneficial Owner (25% or more ownership)',
  OTHERS: 'There are other Beneficial Owners to add',
  NONE: 'There are no Beneficial Owners (Trust/Non-Profit)'
};

/**
 * Form Field Status
 */
export const FIELD_STATUS = {
  PRISTINE: 'pristine',
  TOUCHED: 'touched',
  VALID: 'valid',
  INVALID: 'invalid',
  VALIDATING: 'validating'
};

/**
 * Alert Variants
 */
export const ALERT_VARIANTS = {
  INFO: 'info',
  SUCCESS: 'success',
  WARNING: 'warning',
  ERROR: 'error'
};
```

### Task 12.3: Formatters

```javascript
// src/utils/formatters.js

/**
 * Format date to locale string
 * @param {string|Date} date - Date to format
 * @param {Object} options - Intl.DateTimeFormat options
 * @returns {string} Formatted date string
 */
export const formatDate = (date, options = {}) => {
  if (!date) return '';
  
  const defaultOptions = {
    year: 'numeric',
    month: 'short',
    day: 'numeric'
  };
  
  const dateObj = typeof date === 'string' ? new Date(date) : date;
  
  return dateObj.toLocaleDateString('en-US', { ...defaultOptions, ...options });
};

/**
 * Format date and time
 * @param {string|Date} date - Date to format
 * @returns {string} Formatted date and time string
 */
export const formatDateTime = (date) => {
  return formatDate(date, {
    year: 'numeric',
    month: 'short',
    day: 'numeric',
    hour: '2-digit',
    minute: '2-digit'
  });
};

/**
 * Format file size in human-readable format
 * @param {number} bytes - File size in bytes
 * @returns {string} Formatted file size
 */
export const formatFileSize = (bytes) => {
  if (bytes === 0) return '0 Bytes';
  
  const k = 1024;
  const sizes = ['Bytes', 'KB', 'MB', 'GB'];
  const i = Math.floor(Math.log(bytes) / Math.log(k));
  
  return `${parseFloat((bytes / Math.pow(k, i)).toFixed(2))} ${sizes[i]}`;
};

/**
 * Format SSN with masking
 * @param {string} ssn - SSN value
 * @param {boolean} masked - Whether to mask the SSN
 * @returns {string} Formatted SSN
 */
export const formatSSN = (ssn, masked = true) => {
  if (!ssn) return '';
  
  const cleaned = ssn.replace(/\D/g, '');
  
  if (cleaned.length !== 9) return ssn;
  
  if (masked) {
    return `***-**-${cleaned.slice(-4)}`;
  }
  
  return `${cleaned.slice(0, 3)}-${cleaned.slice(3, 5)}-${cleaned.slice(5)}`;
};

/**
 * Format EIN
 * @param {string} ein - EIN value
 * @returns {string} Formatted EIN
 */
export const formatEIN = (ein) => {
  if (!ein) return '';
  
  const cleaned = ein.replace(/\D/g, '');
  
  if (cleaned.length !== 9) return ein;
  
  return `${cleaned.slice(0, 2)}-${cleaned.slice(2)}`;
};

/**
 * Format phone number
 * @param {string} phone - Phone number
 * @returns {string} Formatted phone number
 */
export const formatPhone = (phone) => {
  if (!phone) return '';
  
  const cleaned = phone.replace(/\D/g, '');
  
  if (cleaned.length === 10) {
    return `(${cleaned.slice(0, 3)}) ${cleaned.slice(3, 6)}-${cleaned.slice(6)}`;
  }
  
  if (cleaned.length === 11 && cleaned[0] === '1') {
    return `+1 (${cleaned.slice(1, 4)}) ${cleaned.slice(4, 7)}-${cleaned.slice(7)}`;
  }
  
  return phone;
};

/**
 * Format ZIP code
 * @param {string} zip - ZIP code
 * @returns {string} Formatted ZIP code
 */
export const formatZipCode = (zip) => {
  if (!zip) return '';
  
  const cleaned = zip.replace(/\D/g, '');
  
  if (cleaned.length === 9) {
    return `${cleaned.slice(0, 5)}-${cleaned.slice(5)}`;
  }
  
  return cleaned.slice(0, 5);
};

/**
 * Format currency
 * @param {number} amount - Amount to format
 * @param {string} currency - Currency code
 * @returns {string} Formatted currency string
 */
export const formatCurrency = (amount, currency = 'USD') => {
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency
  }).format(amount);
};

/**
 * Format percentage
 * @param {number} value - Value to format (0-100)
 * @returns {string} Formatted percentage
 */
export const formatPercentage = (value) => {
  return `${parseFloat(value).toFixed(0)}%`;
};

/**
 * Capitalize first letter of each word
 * @param {string} str - String to capitalize
 * @returns {string} Capitalized string
 */
export const capitalize = (str) => {
  if (!str) return '';
  
  return str
    .toLowerCase()
    .split(' ')
    .map((word) => word.charAt(0).toUpperCase() + word.slice(1))
    .join(' ');
};

/**
 * Truncate string with ellipsis
 * @param {string} str - String to truncate
 * @param {number} maxLength - Maximum length
 * @returns {string} Truncated string
 */
export const truncate = (str, maxLength = 50) => {
  if (!str || str.length <= maxLength) return str;
  
  return `${str.slice(0, maxLength - 3)}...`;
};
```

### Task 12.4: Validators

```javascript
// src/utils/validators.js
import { VALIDATION_RULES } from './constants';

/**
 * Validate required field
 * @param {*} value - Value to validate
 * @returns {string|null} Error message or null
 */
export const required = (value) => {
  if (value === null || value === undefined || value === '') {
    return 'This field is required';
  }
  
  if (Array.isArray(value) && value.length === 0) {
    return 'This field is required';
  }
  
  return null;
};

/**
 * Validate minimum length
 * @param {number} min - Minimum length
 * @returns {Function} Validator function
 */
export const minLength = (min) => (value) => {
  if (!value) return null;
  
  if (value.length < min) {
    return `Must be at least ${min} characters`;
  }
  
  return null;
};

/**
 * Validate maximum length
 * @param {number} max - Maximum length
 * @returns {Function} Validator function
 */
export const maxLength = (max) => (value) => {
  if (!value) return null;
  
  if (value.length > max) {
    return `Must be no more than ${max} characters`;
  }
  
  return null;
};

/**
 * Validate email format
 * @param {string} value - Email to validate
 * @returns {string|null} Error message or null
 */
export const email = (value) => {
  if (!value) return null;
  
  const emailRegex = /^[^\s@]+@[^\s@]+\.[^\s@]+$/;
  
  if (!emailRegex.test(value)) {
    return 'Please enter a valid email address';
  }
  
  return null;
};

/**
 * Validate SSN format
 * @param {string} value - SSN to validate
 * @returns {string|null} Error message or null
 */
export const ssn = (value) => {
  if (!value) return null;
  
  const cleaned = value.replace(/\D/g, '');
  
  if (cleaned.length !== 9) {
    return 'SSN must be 9 digits';
  }
  
  // Basic validation - no all zeros
  if (cleaned === '000000000') {
    return 'Please enter a valid SSN';
  }
  
  return null;
};

/**
 * Validate EIN format
 * @param {string} value - EIN to validate
 * @returns {string|null} Error message or null
 */
export const ein = (value) => {
  if (!value) return null;
  
  const cleaned = value.replace(/\D/g, '');
  
  if (cleaned.length !== 9) {
    return 'EIN must be 9 digits';
  }
  
  return null;
};

/**
 * Validate ZIP code format
 * @param {string} value - ZIP code to validate
 * @returns {string|null} Error message or null
 */
export const zipCode = (value) => {
  if (!value) return null;
  
  const cleaned = value.replace(/\D/g, '');
  
  if (cleaned.length !== 5 && cleaned.length !== 9) {
    return 'Please enter a valid ZIP code';
  }
  
  return null;
};

/**
 * Validate phone number format
 * @param {string} value - Phone number to validate
 * @returns {string|null} Error message or null
 */
export const phone = (value) => {
  if (!value) return null;
  
  const cleaned = value.replace(/\D/g, '');
  
  if (cleaned.length < 10 || cleaned.length > 15) {
    return 'Please enter a valid phone number';
  }
  
  return null;
};

/**
 * Validate date of birth (must be 18+)
 * @param {string} value - Date to validate
 * @returns {string|null} Error message or null
 */
export const dateOfBirth = (value) => {
  if (!value) return null;
  
  const dob = new Date(value);
  const today = new Date();
  
  if (isNaN(dob.getTime())) {
    return 'Please enter a valid date';
  }
  
  // Check if 18 or older
  const age = today.getFullYear() - dob.getFullYear();
  const monthDiff = today.getMonth() - dob.getMonth();
  
  if (age < 18 || (age === 18 && monthDiff < 0)) {
    return 'You must be at least 18 years old';
  }
  
  return null;
};

/**
 * Validate percentage (25-100 for beneficial owners)
 * @param {string|number} value - Percentage to validate
 * @returns {string|null} Error message or null
 */
export const ownershipPercentage = (value) => {
  if (!value) return null;
  
  const num = parseFloat(value);
  
  if (isNaN(num)) {
    return 'Please enter a valid number';
  }
  
  if (num < 25 || num > 100) {
    return 'Ownership must be between 25% and 100%';
  }
  
  return null;
};

/**
 * Compose multiple validators
 * @param {...Function} validators - Validators to compose
 * @returns {Function} Combined validator function
 */
export const compose = (...validators) => (value) => {
  for (const validator of validators) {
    const error = validator(value);
    if (error) return error;
  }
  
  return null;
};

/**
 * Create a validator for a specific field config
 * @param {Object} config - Field configuration
 * @returns {Function} Validator function
 */
export const createFieldValidator = (config) => {
  const validators = [];
  
  if (config.required) {
    validators.push(required);
  }
  
  if (config.minLength) {
    validators.push(minLength(config.minLength));
  }
  
  if (config.maxLength) {
    validators.push(maxLength(config.maxLength));
  }
  
  if (config.type === 'email') {
    validators.push(email);
  }
  
  if (config.type === 'ssn') {
    validators.push(ssn);
  }
  
  if (config.type === 'ein') {
    validators.push(ein);
  }
  
  if (config.type === 'phone') {
    validators.push(phone);
  }
  
  if (config.type === 'zipcode') {
    validators.push(zipCode);
  }
  
  return compose(...validators);
};
```

### Task 12.5: Token Storage

```javascript
// src/utils/tokenStorage.js

const AUTH_TOKEN_KEY = 'auth_token';
const REFRESH_TOKEN_KEY = 'refresh_token';

/**
 * Set auth token in localStorage
 * @param {string} token - Auth token
 */
export const setAuthToken = (token) => {
  if (token) {
    localStorage.setItem(AUTH_TOKEN_KEY, token);
  }
};

/**
 * Get auth token from localStorage
 * @returns {string|null} Auth token
 */
export const getAuthToken = () => {
  return localStorage.getItem(AUTH_TOKEN_KEY);
};

/**
 * Remove auth token from localStorage
 */
export const removeAuthToken = () => {
  localStorage.removeItem(AUTH_TOKEN_KEY);
};

/**
 * Set refresh token in localStorage
 * @param {string} token - Refresh token
 */
export const setRefreshToken = (token) => {
  if (token) {
    localStorage.setItem(REFRESH_TOKEN_KEY, token);
  }
};

/**
 * Get refresh token from localStorage
 * @returns {string|null} Refresh token
 */
export const getRefreshToken = () => {
  return localStorage.getItem(REFRESH_TOKEN_KEY);
};

/**
 * Remove refresh token from localStorage
 */
export const removeRefreshToken = () => {
  localStorage.removeItem(REFRESH_TOKEN_KEY);
};

/**
 * Check if user has valid auth token
 * @returns {boolean} Whether user has auth token
 */
export const hasAuthToken = () => {
  return !!getAuthToken();
};

/**
 * Clear all auth data
 */
export const clearAuthData = () => {
  removeAuthToken();
  removeRefreshToken();
};
```

---

## Part 13: Testing Guidelines

### Task 13.1: Test Setup

```javascript
// src/setupTests.js
import '@testing-library/jest-dom';
import { configure } from '@testing-library/react';

// Configure testing library
configure({
  testIdAttribute: 'data-testid'
});

// Mock window.matchMedia for responsive tests
window.matchMedia = window.matchMedia || function(query) {
  return {
    matches: false,
    media: query,
    onchange: null,
    addListener: jest.fn(),
    removeListener: jest.fn(),
    addEventListener: jest.fn(),
    removeEventListener: jest.fn(),
    dispatchEvent: jest.fn()
  };
};

// Mock localStorage
const localStorageMock = {
  getItem: jest.fn(),
  setItem: jest.fn(),
  removeItem: jest.fn(),
  clear: jest.fn()
};
global.localStorage = localStorageMock;
```

### Task 13.2: Component Test Example

```javascript
// src/components/forms/FullNameComponent/FullNameComponent.test.jsx
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { Provider } from 'react-redux';
import { configureStore } from '@reduxjs/toolkit';
import FullNameComponent from './FullNameComponent';
import uiFieldsReducer from 'ui-lib/store/uiFieldsSlice';

const createTestStore = (preloadedState = {}) => {
  return configureStore({
    reducer: {
      ui: uiFieldsReducer
    },
    preloadedState
  });
};

const renderWithProvider = (component, { store = createTestStore() } = {}) => {
  return render(
    <Provider store={store}>
      {component}
    </Provider>
  );
};

describe('FullNameComponent', () => {
  it('renders all name fields', () => {
    renderWithProvider(
      <FullNameComponent legend="Your Name" fieldIdPrefix="test" />
    );

    expect(screen.getByLabelText(/first name/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/middle initial/i)).toBeInTheDocument();
    expect(screen.getByLabelText(/last name/i)).toBeInTheDocument();
  });

  it('hides middle name when showMiddle is false', () => {
    renderWithProvider(
      <FullNameComponent 
        legend="Your Name" 
        fieldIdPrefix="test" 
        showMiddle={false} 
      />
    );

    expect(screen.queryByLabelText(/middle initial/i)).not.toBeInTheDocument();
  });

  it('calls onChange when field values change', () => {
    const handleChange = jest.fn();
    
    renderWithProvider(
      <FullNameComponent 
        legend="Your Name" 
        fieldIdPrefix="test" 
        onChange={handleChange}
      />
    );

    fireEvent.change(screen.getByLabelText(/first name/i), {
      target: { value: 'John' }
    });

    expect(handleChange).toHaveBeenCalledWith('firstName', 'John');
  });

  it('displays legend when provided', () => {
    renderWithProvider(
      <FullNameComponent legend="Your Legal Name" fieldIdPrefix="test" />
    );

    expect(screen.getByText('Your Legal Name')).toBeInTheDocument();
  });
});
```

---

## Summary

This document provides a comprehensive AI prompt for building a React UI project with the following architecture:

### Architecture Overview
- **React** with JSX (no TypeScript)
- **Redux** with Immutable.js for state management
- **Redux Saga** for API integration
- **Webpack** as build tool
- **SCSS** with mobile-first approach

### Key Components
1. **Pages**: Login, Dashboard, Entity/Individual, Control Individual, Beneficial Owner, Upload Documents, E-Sign, Confirmation
2. **Forms**: FullName, Address, Identity, SSN, EIN, OtherGovtID, Title, EntityType
3. **Dashboard**: TaskList, ToDoTaskCard, DoneTaskCard
4. **Navigation**: StepProgress, ProtectedRoute, NavigationGuards

### State Management
- **authSlice**: User authentication state
- **tasksSlice**: Task list and details
- **formsSlice**: Form data and submission state
- **navigationSlice**: Multi-step flow tracking

### Sagas
- **authSaga**: Login, logout, token refresh
- **tasksSaga**: Fetch tasks, task details, status updates
- **formsSaga**: Get/post form data, save drafts
- **uploadSaga**: File upload with progress, file management

### Utilities
- Constants and enums for consistent values
- Formatters for dates, currency, phone, SSN, etc.
- Validators for all field types
- Token storage for authentication

### Code Standards
- 120 characters per line max
- 75 lines per function max
- 250 lines per file max
- ESLint and Sonar rules compliance
- React Testing Library for unit tests

---

**End of Document**
