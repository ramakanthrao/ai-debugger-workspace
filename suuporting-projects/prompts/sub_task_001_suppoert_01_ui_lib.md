# AI Prompt: React UI Component Library

## Overview

Create a comprehensive React UI component library with form components, view components, and a custom CSS theme system built from scratch (no third-party CSS frameworks like Bootstrap, MUI, or Tailwind).

**Why build a custom UI library?**
This project is intentionally designed to be simple and educational, providing:
- Deep understanding of UI component implementation patterns
- Full control over styling and behavior
- Opportunity to fix UI bugs internally without waiting for upstream fixes
- Learning experience for React, Redux, and CSS architecture

---

## Project Setup

### Initialize Project

```bash
# Create the library project
npx create-react-app ui-lib --template typescript
cd ui-lib

# Install core dependencies
npm install @reduxjs/toolkit react-redux immutable
npm install --save-dev @types/react @types/react-dom

# Install development tools
npm install --save-dev sass stylelint storybook @storybook/react
npm install --save-dev jest @testing-library/react @testing-library/jest-dom

# Initialize Storybook for component documentation
npx storybook@latest init
```

### Project Structure

```
ui-lib/
├── src/
│   ├── components/
│   │   ├── forms/
│   │   │   ├── Form/
│   │   │   ├── Input/
│   │   │   ├── Select/
│   │   │   ├── Button/
│   │   │   ├── Fieldset/
│   │   │   ├── Legend/
│   │   │   ├── Datalist/
│   │   │   ├── Output/
│   │   │   ├── Option/
│   │   │   ├── Optgroup/
│   │   │   ├── RadioGroup/
│   │   │   ├── Checkbox/
│   │   │   ├── DOBInput/
│   │   │   ├── PercentInput/
│   │   │   ├── SSNInput/
│   │   │   ├── EINInput/
│   │   │   ├── ZipCodeInput/
│   │   │   ├── AddressInput/
│   │   │   ├── NameInput/
│   │   │   └── index.ts
│   │   ├── feedback/
│   │   │   ├── Alert/
│   │   │   ├── Toast/
│   │   │   ├── Modal/
│   │   │   ├── HelpPopup/
│   │   │   └── index.ts
│   │   ├── navigation/
│   │   │   ├── Navbar/
│   │   │   ├── NavLink/
│   │   │   ├── Tabs/
│   │   │   ├── HamburgerMenu/
│   │   │   └── index.ts
│   │   ├── layout/
│   │   │   ├── Header/
│   │   │   ├── Footer/
│   │   │   ├── PageLayout/
│   │   │   ├── PageBody/
│   │   │   ├── ElemContainer/
│   │   │   ├── SectionContainer/
│   │   │   ├── GroupContainer/
│   │   │   ├── PanelContainer/
│   │   │   ├── MainPanelContainer/
│   │   │   ├── PageBodyContainer/
│   │   │   └── index.ts
│   │   ├── display/
│   │   │   ├── Card/
│   │   │   ├── Heading/
│   │   │   ├── MarkupRenderer/
│   │   │   └── index.ts
│   │   └── index.ts
│   ├── store/
│   │   ├── slices/
│   │   │   └── uiFieldsSlice.ts
│   │   ├── actions/
│   │   │   └── fieldActions.ts
│   │   ├── selectors/
│   │   │   └── fieldSelectors.ts
│   │   └── index.ts
│   ├── hooks/
│   │   ├── useField.ts
│   │   ├── useForm.ts
│   │   ├── useResponsive.ts
│   │   └── index.ts
│   ├── theme/
│   │   ├── variables/
│   │   │   ├── _colors.scss
│   │   │   ├── _typography.scss
│   │   │   ├── _spacing.scss
│   │   │   └── _breakpoints.scss
│   │   ├── mixins/
│   │   │   ├── _responsive.scss
│   │   │   ├── _flex.scss
│   │   │   └── _forms.scss
│   │   ├── base/
│   │   │   ├── _reset.scss
│   │   │   └── _global.scss
│   │   └── index.scss
│   ├── utils/
│   │   ├── validation.ts
│   │   ├── formatters.ts
│   │   └── index.ts
│   ├── types/
│   │   ├── form.types.ts
│   │   ├── field.types.ts
│   │   ├── layout.types.ts
│   │   └── index.ts
│   └── index.ts
├── stories/
│   └── (Storybook stories)
├── package.json
└── tsconfig.json
```

---

## Part 1: Theme System (CSS Architecture)

### Task 1.1: Create CSS Variables and Base Styles

Create a mobile-first responsive theme system with CSS custom properties.

**Reference:** Build internal CSS similar to Bootstrap's approach but simplified.

```scss
// src/theme/variables/_colors.scss
:root {
  // Primary palette
  --color-primary: #0d6efd;
  --color-primary-hover: #0b5ed7;
  --color-primary-active: #0a58ca;
  
  // Secondary palette
  --color-secondary: #6c757d;
  --color-secondary-hover: #5c636a;
  
  // Status colors
  --color-success: #198754;
  --color-danger: #dc3545;
  --color-warning: #ffc107;
  --color-info: #0dcaf0;
  
  // Neutral colors
  --color-white: #ffffff;
  --color-black: #000000;
  --color-gray-100: #f8f9fa;
  --color-gray-200: #e9ecef;
  --color-gray-300: #dee2e6;
  --color-gray-400: #ced4da;
  --color-gray-500: #adb5bd;
  --color-gray-600: #6c757d;
  --color-gray-700: #495057;
  --color-gray-800: #343a40;
  --color-gray-900: #212529;
  
  // Semantic colors
  --color-body-bg: var(--color-white);
  --color-body-text: var(--color-gray-900);
  --color-border: var(--color-gray-300);
  --color-input-bg: var(--color-white);
  --color-input-border: var(--color-gray-400);
  --color-input-focus: var(--color-primary);
  --color-disabled-bg: var(--color-gray-200);
  --color-disabled-text: var(--color-gray-600);
}
```

```scss
// src/theme/variables/_typography.scss
:root {
  // Font families
  --font-family-base: system-ui, -apple-system, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
  --font-family-mono: SFMono-Regular, Menlo, Monaco, Consolas, monospace;
  
  // Font sizes (mobile-first)
  --font-size-base: 1rem;      // 16px
  --font-size-sm: 0.875rem;    // 14px
  --font-size-lg: 1.125rem;    // 18px
  --font-size-xs: 0.75rem;     // 12px
  
  // Heading sizes
  --font-size-h1: 2rem;
  --font-size-h2: 1.75rem;
  --font-size-h3: 1.5rem;
  --font-size-h4: 1.25rem;
  --font-size-h5: 1.125rem;
  --font-size-h6: 1rem;
  --font-size-h7: 0.875rem;
  
  // Font weights
  --font-weight-normal: 400;
  --font-weight-medium: 500;
  --font-weight-semibold: 600;
  --font-weight-bold: 700;
  
  // Line heights
  --line-height-base: 1.5;
  --line-height-sm: 1.25;
  --line-height-lg: 2;
}
```

```scss
// src/theme/variables/_spacing.scss
:root {
  // Spacing scale
  --spacing-0: 0;
  --spacing-1: 0.25rem;   // 4px
  --spacing-2: 0.5rem;    // 8px
  --spacing-3: 0.75rem;   // 12px
  --spacing-4: 1rem;      // 16px
  --spacing-5: 1.5rem;    // 24px
  --spacing-6: 2rem;      // 32px
  --spacing-7: 2.5rem;    // 40px
  --spacing-8: 3rem;      // 48px
  
  // Border radius
  --radius-sm: 0.25rem;
  --radius-md: 0.375rem;
  --radius-lg: 0.5rem;
  --radius-xl: 1rem;
  --radius-full: 9999px;
  
  // Shadows
  --shadow-sm: 0 1px 2px rgba(0, 0, 0, 0.05);
  --shadow-md: 0 4px 6px rgba(0, 0, 0, 0.1);
  --shadow-lg: 0 10px 15px rgba(0, 0, 0, 0.1);
  --shadow-xl: 0 20px 25px rgba(0, 0, 0, 0.15);
}
```

```scss
// src/theme/variables/_breakpoints.scss
// Mobile-first breakpoints
$breakpoint-sm: 576px;   // Small devices (landscape phones)
$breakpoint-md: 768px;   // Medium devices (tablets)
$breakpoint-lg: 992px;   // Large devices (desktops)
$breakpoint-xl: 1200px;  // Extra large devices
$breakpoint-xxl: 1400px; // Extra extra large

:root {
  --breakpoint-sm: #{$breakpoint-sm};
  --breakpoint-md: #{$breakpoint-md};
  --breakpoint-lg: #{$breakpoint-lg};
  --breakpoint-xl: #{$breakpoint-xl};
  --breakpoint-xxl: #{$breakpoint-xxl};
}
```

---

## Part 2: Redux State Management

### Task 2.1: Create UI Fields Redux Slice

Implement Redux state management for form fields using Redux Toolkit and Immutable.js.

**Reference:** [Redux Toolkit](https://redux-toolkit.js.org/)

```typescript
// src/types/field.types.ts
export interface FieldState {
  value: any;
  touched: boolean;
  dirty: boolean;
  valid: boolean;
  errors: string[];
  meta?: Record<string, any>;
}

export interface FormState {
  fields: Record<string, FieldState>;
  isSubmitting: boolean;
  isValid: boolean;
  submitCount: number;
}

export interface UIFieldsState {
  forms: Record<string, FormState>;
}

export interface FieldPayload {
  formId: string;
  fieldId: string;
  value?: any;
  errors?: string[];
  meta?: Record<string, any>;
}

export interface BulkFieldPayload {
  formId: string;
  fields: Record<string, Partial<FieldState>>;
}
```

```typescript
// src/store/slices/uiFieldsSlice.ts
import { createSlice, PayloadAction } from '@reduxjs/toolkit';
import { Map, fromJS } from 'immutable';
import { 
  UIFieldsState, 
  FieldPayload, 
  BulkFieldPayload,
  FieldState 
} from '../../types/field.types';

const initialFieldState: FieldState = {
  value: '',
  touched: false,
  dirty: false,
  valid: true,
  errors: [],
  meta: {}
};

const initialState: UIFieldsState = {
  forms: {}
};

export const uiFieldsSlice = createSlice({
  name: 'ui/fields',
  initialState,
  reducers: {
    // Single field operations
    createField: (state, action: PayloadAction<FieldPayload>) => {
      const { formId, fieldId, value = '', meta = {} } = action.payload;
      if (!state.forms[formId]) {
        state.forms[formId] = {
          fields: {},
          isSubmitting: false,
          isValid: true,
          submitCount: 0
        };
      }
      state.forms[formId].fields[fieldId] = {
        ...initialFieldState,
        value,
        meta
      };
    },
    
    updateField: (state, action: PayloadAction<FieldPayload>) => {
      const { formId, fieldId, value, errors, meta } = action.payload;
      const field = state.forms[formId]?.fields[fieldId];
      if (field) {
        if (value !== undefined) {
          field.value = value;
          field.dirty = true;
        }
        if (errors !== undefined) {
          field.errors = errors;
          field.valid = errors.length === 0;
        }
        if (meta !== undefined) {
          field.meta = { ...field.meta, ...meta };
        }
      }
    },
    
    touchField: (state, action: PayloadAction<{ formId: string; fieldId: string }>) => {
      const { formId, fieldId } = action.payload;
      const field = state.forms[formId]?.fields[fieldId];
      if (field) {
        field.touched = true;
      }
    },
    
    deleteField: (state, action: PayloadAction<{ formId: string; fieldId: string }>) => {
      const { formId, fieldId } = action.payload;
      if (state.forms[formId]?.fields[fieldId]) {
        delete state.forms[formId].fields[fieldId];
      }
    },
    
    // Bulk operations
    bulkCreateFields: (state, action: PayloadAction<BulkFieldPayload>) => {
      const { formId, fields } = action.payload;
      if (!state.forms[formId]) {
        state.forms[formId] = {
          fields: {},
          isSubmitting: false,
          isValid: true,
          submitCount: 0
        };
      }
      Object.entries(fields).forEach(([fieldId, fieldData]) => {
        state.forms[formId].fields[fieldId] = {
          ...initialFieldState,
          ...fieldData
        };
      });
    },
    
    bulkUpdateFields: (state, action: PayloadAction<BulkFieldPayload>) => {
      const { formId, fields } = action.payload;
      Object.entries(fields).forEach(([fieldId, fieldData]) => {
        const field = state.forms[formId]?.fields[fieldId];
        if (field) {
          Object.assign(field, fieldData);
          if (fieldData.value !== undefined) field.dirty = true;
          if (fieldData.errors !== undefined) {
            field.valid = fieldData.errors.length === 0;
          }
        }
      });
    },
    
    bulkDeleteFields: (state, action: PayloadAction<{ formId: string; fieldIds: string[] }>) => {
      const { formId, fieldIds } = action.payload;
      fieldIds.forEach(fieldId => {
        if (state.forms[formId]?.fields[fieldId]) {
          delete state.forms[formId].fields[fieldId];
        }
      });
    },
    
    // Form operations
    createForm: (state, action: PayloadAction<{ formId: string }>) => {
      const { formId } = action.payload;
      state.forms[formId] = {
        fields: {},
        isSubmitting: false,
        isValid: true,
        submitCount: 0
      };
    },
    
    deleteForm: (state, action: PayloadAction<{ formId: string }>) => {
      const { formId } = action.payload;
      delete state.forms[formId];
    },
    
    resetForm: (state, action: PayloadAction<{ formId: string }>) => {
      const { formId } = action.payload;
      if (state.forms[formId]) {
        Object.values(state.forms[formId].fields).forEach(field => {
          field.value = '';
          field.touched = false;
          field.dirty = false;
          field.valid = true;
          field.errors = [];
        });
        state.forms[formId].isSubmitting = false;
        state.forms[formId].submitCount = 0;
      }
    },
    
    setFormSubmitting: (state, action: PayloadAction<{ formId: string; isSubmitting: boolean }>) => {
      const { formId, isSubmitting } = action.payload;
      if (state.forms[formId]) {
        state.forms[formId].isSubmitting = isSubmitting;
        if (isSubmitting) {
          state.forms[formId].submitCount += 1;
        }
      }
    },
    
    validateForm: (state, action: PayloadAction<{ formId: string }>) => {
      const { formId } = action.payload;
      if (state.forms[formId]) {
        const isValid = Object.values(state.forms[formId].fields).every(f => f.valid);
        state.forms[formId].isValid = isValid;
      }
    }
  }
});

export const {
  createField,
  updateField,
  touchField,
  deleteField,
  bulkCreateFields,
  bulkUpdateFields,
  bulkDeleteFields,
  createForm,
  deleteForm,
  resetForm,
  setFormSubmitting,
  validateForm
} = uiFieldsSlice.actions;

export default uiFieldsSlice.reducer;
```

```typescript
// src/store/selectors/fieldSelectors.ts
import { createSelector } from '@reduxjs/toolkit';

interface RootState {
  ui: {
    fields: import('../../types/field.types').UIFieldsState;
  };
}

export const selectUIFields = (state: RootState) => state.ui.fields;

export const selectForm = (formId: string) => 
  createSelector(selectUIFields, (uiFields) => uiFields.forms[formId]);

export const selectField = (formId: string, fieldId: string) =>
  createSelector(selectUIFields, (uiFields) => uiFields.forms[formId]?.fields[fieldId]);

export const selectFieldValue = (formId: string, fieldId: string) =>
  createSelector(selectField(formId, fieldId), (field) => field?.value);

export const selectFieldErrors = (formId: string, fieldId: string) =>
  createSelector(selectField(formId, fieldId), (field) => field?.errors || []);

export const selectFormValues = (formId: string) =>
  createSelector(selectForm(formId), (form) => {
    if (!form) return {};
    return Object.entries(form.fields).reduce((acc, [key, field]) => {
      acc[key] = field.value;
      return acc;
    }, {} as Record<string, any>);
  });

export const selectFormIsValid = (formId: string) =>
  createSelector(selectForm(formId), (form) => form?.isValid ?? true);

export const selectFormIsSubmitting = (formId: string) =>
  createSelector(selectForm(formId), (form) => form?.isSubmitting ?? false);
```

---

## Part 3: Custom Hooks

### Task 3.1: Create Form and Field Hooks

```typescript
// src/hooks/useField.ts
import { useCallback, useMemo } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  createField,
  updateField,
  touchField,
  deleteField
} from '../store/slices/uiFieldsSlice';
import { selectField } from '../store/selectors/fieldSelectors';
import { FieldState } from '../types/field.types';

interface UseFieldOptions {
  formId: string;
  fieldId: string;
  defaultValue?: any;
  validate?: (value: any) => string[];
}

interface UseFieldReturn {
  value: any;
  touched: boolean;
  dirty: boolean;
  valid: boolean;
  errors: string[];
  onChange: (value: any) => void;
  onFocus: () => void;
  onBlur: () => void;
  reset: () => void;
  setValue: (value: any) => void;
  setErrors: (errors: string[]) => void;
}

export const useField = (options: UseFieldOptions): UseFieldReturn => {
  const { formId, fieldId, defaultValue = '', validate } = options;
  const dispatch = useDispatch();
  
  const field = useSelector(selectField(formId, fieldId)) || {
    value: defaultValue,
    touched: false,
    dirty: false,
    valid: true,
    errors: []
  };

  const onChange = useCallback((value: any) => {
    const errors = validate ? validate(value) : [];
    dispatch(updateField({ formId, fieldId, value, errors }));
  }, [dispatch, formId, fieldId, validate]);

  const onFocus = useCallback(() => {
    // Custom focus logic if needed
  }, []);

  const onBlur = useCallback(() => {
    dispatch(touchField({ formId, fieldId }));
    if (validate) {
      const errors = validate(field.value);
      dispatch(updateField({ formId, fieldId, errors }));
    }
  }, [dispatch, formId, fieldId, field.value, validate]);

  const reset = useCallback(() => {
    dispatch(updateField({ 
      formId, 
      fieldId, 
      value: defaultValue,
      errors: []
    }));
  }, [dispatch, formId, fieldId, defaultValue]);

  const setValue = useCallback((value: any) => {
    dispatch(updateField({ formId, fieldId, value }));
  }, [dispatch, formId, fieldId]);

  const setErrors = useCallback((errors: string[]) => {
    dispatch(updateField({ formId, fieldId, errors }));
  }, [dispatch, formId, fieldId]);

  return {
    value: field.value,
    touched: field.touched,
    dirty: field.dirty,
    valid: field.valid,
    errors: field.errors,
    onChange,
    onFocus,
    onBlur,
    reset,
    setValue,
    setErrors
  };
};
```

```typescript
// src/hooks/useForm.ts
import { useCallback, useEffect } from 'react';
import { useDispatch, useSelector } from 'react-redux';
import {
  createForm,
  deleteForm,
  resetForm,
  setFormSubmitting,
  validateForm,
  bulkCreateFields,
  bulkUpdateFields
} from '../store/slices/uiFieldsSlice';
import {
  selectForm,
  selectFormValues,
  selectFormIsValid,
  selectFormIsSubmitting
} from '../store/selectors/fieldSelectors';

interface UseFormOptions {
  formId: string;
  initialValues?: Record<string, any>;
  onSubmit?: (values: Record<string, any>) => void | Promise<void>;
  validate?: (values: Record<string, any>) => Record<string, string[]>;
}

interface UseFormReturn {
  values: Record<string, any>;
  isValid: boolean;
  isSubmitting: boolean;
  handleSubmit: (e?: React.FormEvent) => Promise<void>;
  reset: () => void;
  setValues: (values: Record<string, any>) => void;
  validateAll: () => boolean;
}

export const useForm = (options: UseFormOptions): UseFormReturn => {
  const { formId, initialValues = {}, onSubmit, validate } = options;
  const dispatch = useDispatch();
  
  const form = useSelector(selectForm(formId));
  const values = useSelector(selectFormValues(formId));
  const isValid = useSelector(selectFormIsValid(formId));
  const isSubmitting = useSelector(selectFormIsSubmitting(formId));

  // Initialize form on mount
  useEffect(() => {
    dispatch(createForm({ formId }));
    if (Object.keys(initialValues).length > 0) {
      const fields = Object.entries(initialValues).reduce((acc, [key, value]) => {
        acc[key] = { value };
        return acc;
      }, {} as Record<string, { value: any }>);
      dispatch(bulkCreateFields({ formId, fields }));
    }
    return () => {
      dispatch(deleteForm({ formId }));
    };
  }, [formId]);

  const handleSubmit = useCallback(async (e?: React.FormEvent) => {
    if (e) e.preventDefault();
    
    dispatch(setFormSubmitting({ formId, isSubmitting: true }));
    
    // Validate all fields
    if (validate) {
      const errors = validate(values);
      const fields = Object.entries(errors).reduce((acc, [key, errs]) => {
        acc[key] = { errors: errs };
        return acc;
      }, {} as Record<string, { errors: string[] }>);
      dispatch(bulkUpdateFields({ formId, fields }));
      dispatch(validateForm({ formId }));
    }
    
    if (onSubmit && isValid) {
      try {
        await onSubmit(values);
      } catch (error) {
        console.error('Form submission error:', error);
      }
    }
    
    dispatch(setFormSubmitting({ formId, isSubmitting: false }));
  }, [dispatch, formId, values, isValid, onSubmit, validate]);

  const reset = useCallback(() => {
    dispatch(resetForm({ formId }));
    if (Object.keys(initialValues).length > 0) {
      const fields = Object.entries(initialValues).reduce((acc, [key, value]) => {
        acc[key] = { value };
        return acc;
      }, {} as Record<string, { value: any }>);
      dispatch(bulkUpdateFields({ formId, fields }));
    }
  }, [dispatch, formId, initialValues]);

  const setValues = useCallback((newValues: Record<string, any>) => {
    const fields = Object.entries(newValues).reduce((acc, [key, value]) => {
      acc[key] = { value };
      return acc;
    }, {} as Record<string, { value: any }>);
    dispatch(bulkUpdateFields({ formId, fields }));
  }, [dispatch, formId]);

  const validateAll = useCallback(() => {
    if (validate) {
      const errors = validate(values);
      const fields = Object.entries(errors).reduce((acc, [key, errs]) => {
        acc[key] = { errors: errs };
        return acc;
      }, {} as Record<string, { errors: string[] }>);
      dispatch(bulkUpdateFields({ formId, fields }));
    }
    dispatch(validateForm({ formId }));
    return isValid;
  }, [dispatch, formId, values, validate, isValid]);

  return {
    values,
    isValid,
    isSubmitting,
    handleSubmit,
    reset,
    setValues,
    validateAll
  };
};
```

```typescript
// src/hooks/useResponsive.ts
import { useState, useEffect, useCallback } from 'react';

type Breakpoint = 'xs' | 'sm' | 'md' | 'lg' | 'xl' | 'xxl';

interface ResponsiveState {
  breakpoint: Breakpoint;
  isMobile: boolean;
  isTablet: boolean;
  isDesktop: boolean;
  width: number;
}

const breakpoints = {
  xs: 0,
  sm: 576,
  md: 768,
  lg: 992,
  xl: 1200,
  xxl: 1400
};

const getBreakpoint = (width: number): Breakpoint => {
  if (width >= breakpoints.xxl) return 'xxl';
  if (width >= breakpoints.xl) return 'xl';
  if (width >= breakpoints.lg) return 'lg';
  if (width >= breakpoints.md) return 'md';
  if (width >= breakpoints.sm) return 'sm';
  return 'xs';
};

export const useResponsive = (): ResponsiveState => {
  const [state, setState] = useState<ResponsiveState>(() => {
    const width = typeof window !== 'undefined' ? window.innerWidth : 1024;
    const breakpoint = getBreakpoint(width);
    return {
      breakpoint,
      isMobile: width < breakpoints.md,
      isTablet: width >= breakpoints.md && width < breakpoints.lg,
      isDesktop: width >= breakpoints.lg,
      width
    };
  });

  const handleResize = useCallback(() => {
    const width = window.innerWidth;
    const breakpoint = getBreakpoint(width);
    setState({
      breakpoint,
      isMobile: width < breakpoints.md,
      isTablet: width >= breakpoints.md && width < breakpoints.lg,
      isDesktop: width >= breakpoints.lg,
      width
    });
  }, []);

  useEffect(() => {
    window.addEventListener('resize', handleResize);
    return () => window.removeEventListener('resize', handleResize);
  }, [handleResize]);

  return state;
};
```

---

## Part 4: Form Components

### Task 4.1: Form Component

**Reference:** [MDN Form Element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/form)

```typescript
// src/components/forms/Form/Form.tsx
import React, { createContext, useContext, ReactNode } from 'react';
import { useForm } from '../../../hooks/useForm';
import './Form.scss';

interface FormContextValue {
  formId: string;
  isSubmitting: boolean;
  isValid: boolean;
}

const FormContext = createContext<FormContextValue | null>(null);

export const useFormContext = () => {
  const context = useContext(FormContext);
  if (!context) {
    throw new Error('useFormContext must be used within a Form component');
  }
  return context;
};

interface FormProps {
  formId: string;
  initialValues?: Record<string, any>;
  onSubmit?: (values: Record<string, any>) => void | Promise<void>;
  validate?: (values: Record<string, any>) => Record<string, string[]>;
  children: ReactNode;
  className?: string;
  autoComplete?: 'on' | 'off';
  noValidate?: boolean;
  method?: 'get' | 'post' | 'dialog';
  action?: string;
  encType?: 'application/x-www-form-urlencoded' | 'multipart/form-data' | 'text/plain';
  target?: '_self' | '_blank' | '_parent' | '_top';
  name?: string;
}

export const Form: React.FC<FormProps> = ({
  formId,
  initialValues,
  onSubmit,
  validate,
  children,
  className = '',
  autoComplete = 'off',
  noValidate = true,
  method,
  action,
  encType,
  target,
  name
}) => {
  const {
    isValid,
    isSubmitting,
    handleSubmit
  } = useForm({ formId, initialValues, onSubmit, validate });

  const contextValue: FormContextValue = {
    formId,
    isSubmitting,
    isValid
  };

  return (
    <FormContext.Provider value={contextValue}>
      <form
        id={formId}
        name={name || formId}
        className={`ui-form ${className}`.trim()}
        onSubmit={handleSubmit}
        autoComplete={autoComplete}
        noValidate={noValidate}
        method={method}
        action={action}
        encType={encType}
        target={target}
        aria-busy={isSubmitting}
      >
        {children}
      </form>
    </FormContext.Provider>
  );
};
```

```scss
// src/components/forms/Form/Form.scss
.ui-form {
  width: 100%;
  
  &[aria-busy="true"] {
    opacity: 0.7;
    pointer-events: none;
  }
}
```

### Task 4.2: Input Component

**Reference:** [MDN Input Element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/input)

```typescript
// src/components/forms/Input/Input.tsx
import React, { forwardRef, useId } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import './Input.scss';

type InputType = 
  | 'text' | 'password' | 'email' | 'number' | 'tel' | 'url'
  | 'search' | 'date' | 'time' | 'datetime-local' | 'month' | 'week'
  | 'color' | 'file' | 'range' | 'hidden';

interface InputProps {
  fieldId: string;
  type?: InputType;
  label?: string;
  placeholder?: string;
  helpText?: string;
  disabled?: boolean;
  readOnly?: boolean;
  required?: boolean;
  autoFocus?: boolean;
  autoComplete?: string;
  min?: number | string;
  max?: number | string;
  step?: number | string;
  minLength?: number;
  maxLength?: number;
  pattern?: string;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
  validate?: (value: any) => string[];
  onChange?: (value: any, event: React.ChangeEvent<HTMLInputElement>) => void;
  onFocus?: (event: React.FocusEvent<HTMLInputElement>) => void;
  onBlur?: (event: React.FocusEvent<HTMLInputElement>) => void;
}

export const Input = forwardRef<HTMLInputElement, InputProps>(({
  fieldId,
  type = 'text',
  label,
  placeholder,
  helpText,
  disabled = false,
  readOnly = false,
  required = false,
  autoFocus = false,
  autoComplete,
  min,
  max,
  step,
  minLength,
  maxLength,
  pattern,
  size = 'md',
  className = '',
  validate,
  onChange: customOnChange,
  onFocus: customOnFocus,
  onBlur: customOnBlur
}, ref) => {
  const { formId } = useFormContext();
  const uniqueId = useId();
  const inputId = `${formId}-${fieldId}-${uniqueId}`;
  const errorId = `${inputId}-error`;
  const helpId = `${inputId}-help`;
  
  const {
    value,
    touched,
    errors,
    valid,
    onChange,
    onFocus,
    onBlur
  } = useField({ formId, fieldId, validate });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = type === 'number' ? e.target.valueAsNumber : e.target.value;
    onChange(newValue);
    customOnChange?.(newValue, e);
  };

  const handleFocus = (e: React.FocusEvent<HTMLInputElement>) => {
    onFocus();
    customOnFocus?.(e);
  };

  const handleBlur = (e: React.FocusEvent<HTMLInputElement>) => {
    onBlur();
    customOnBlur?.(e);
  };

  const hasError = touched && !valid && errors.length > 0;

  return (
    <div className={`ui-input-wrapper ui-input--${size} ${className}`.trim()}>
      {label && (
        <label htmlFor={inputId} className="ui-input__label">
          {label}
          {required && <span className="ui-input__required" aria-hidden="true">*</span>}
        </label>
      )}
      
      <input
        ref={ref}
        id={inputId}
        name={fieldId}
        type={type}
        value={value ?? ''}
        onChange={handleChange}
        onFocus={handleFocus}
        onBlur={handleBlur}
        placeholder={placeholder}
        disabled={disabled}
        readOnly={readOnly}
        required={required}
        autoFocus={autoFocus}
        autoComplete={autoComplete}
        min={min}
        max={max}
        step={step}
        minLength={minLength}
        maxLength={maxLength}
        pattern={pattern}
        className={`ui-input ${hasError ? 'ui-input--error' : ''}`}
        aria-invalid={hasError}
        aria-describedby={`${helpText ? helpId : ''} ${hasError ? errorId : ''}`.trim() || undefined}
      />
      
      {helpText && !hasError && (
        <span id={helpId} className="ui-input__help">
          {helpText}
        </span>
      )}
      
      {hasError && (
        <div id={errorId} className="ui-input__errors" role="alert">
          {errors.map((error, index) => (
            <span key={index} className="ui-input__error">
              {error}
            </span>
          ))}
        </div>
      )}
    </div>
  );
});

Input.displayName = 'Input';
```

```scss
// src/components/forms/Input/Input.scss
.ui-input-wrapper {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
  margin-bottom: var(--spacing-4);
}

.ui-input__label {
  font-size: var(--font-size-sm);
  font-weight: var(--font-weight-medium);
  color: var(--color-gray-700);
}

.ui-input__required {
  color: var(--color-danger);
  margin-left: var(--spacing-1);
}

.ui-input {
  width: 100%;
  padding: var(--spacing-2) var(--spacing-3);
  font-size: var(--font-size-base);
  font-family: var(--font-family-base);
  line-height: var(--line-height-base);
  color: var(--color-body-text);
  background-color: var(--color-input-bg);
  border: 1px solid var(--color-input-border);
  border-radius: var(--radius-md);
  transition: border-color 0.15s ease-in-out, box-shadow 0.15s ease-in-out;
  
  &:focus {
    outline: none;
    border-color: var(--color-input-focus);
    box-shadow: 0 0 0 3px rgba(13, 110, 253, 0.25);
  }
  
  &:disabled {
    background-color: var(--color-disabled-bg);
    color: var(--color-disabled-text);
    cursor: not-allowed;
  }
  
  &::placeholder {
    color: var(--color-gray-500);
  }
  
  &--error {
    border-color: var(--color-danger);
    
    &:focus {
      box-shadow: 0 0 0 3px rgba(220, 53, 69, 0.25);
    }
  }
}

// Size variants
.ui-input--sm .ui-input {
  padding: var(--spacing-1) var(--spacing-2);
  font-size: var(--font-size-sm);
}

.ui-input--lg .ui-input {
  padding: var(--spacing-3) var(--spacing-4);
  font-size: var(--font-size-lg);
}

.ui-input__help {
  font-size: var(--font-size-xs);
  color: var(--color-gray-600);
}

.ui-input__errors {
  display: flex;
  flex-direction: column;
  gap: var(--spacing-1);
}

.ui-input__error {
  font-size: var(--font-size-xs);
  color: var(--color-danger);
}
```

### Task 4.3: Select Component

**Reference:** [MDN Select Element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/select)

```typescript
// src/components/forms/Select/Select.tsx
import React, { forwardRef, useId, ReactNode } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import './Select.scss';

interface SelectProps {
  fieldId: string;
  label?: string;
  helpText?: string;
  placeholder?: string;
  disabled?: boolean;
  required?: boolean;
  multiple?: boolean;
  size?: 'sm' | 'md' | 'lg';
  className?: string;
  children: ReactNode;
  validate?: (value: any) => string[];
  onChange?: (value: any, event: React.ChangeEvent<HTMLSelectElement>) => void;
  onFocus?: (event: React.FocusEvent<HTMLSelectElement>) => void;
  onBlur?: (event: React.FocusEvent<HTMLSelectElement>) => void;
}

export const Select = forwardRef<HTMLSelectElement, SelectProps>(({
  fieldId,
  label,
  helpText,
  placeholder,
  disabled = false,
  required = false,
  multiple = false,
  size = 'md',
  className = '',
  children,
  validate,
  onChange: customOnChange,
  onFocus: customOnFocus,
  onBlur: customOnBlur
}, ref) => {
  const { formId } = useFormContext();
  const uniqueId = useId();
  const selectId = `${formId}-${fieldId}-${uniqueId}`;
  const errorId = `${selectId}-error`;
  const helpId = `${selectId}-help`;
  
  const {
    value,
    touched,
    errors,
    valid,
    onChange,
    onFocus,
    onBlur
  } = useField({ formId, fieldId, validate });

  const handleChange = (e: React.ChangeEvent<HTMLSelectElement>) => {
    let newValue: any;
    if (multiple) {
      newValue = Array.from(e.target.selectedOptions, opt => opt.value);
    } else {
      newValue = e.target.value;
    }
    onChange(newValue);
    customOnChange?.(newValue, e);
  };

  const handleFocus = (e: React.FocusEvent<HTMLSelectElement>) => {
    onFocus();
    customOnFocus?.(e);
  };

  const handleBlur = (e: React.FocusEvent<HTMLSelectElement>) => {
    onBlur();
    customOnBlur?.(e);
  };

  const hasError = touched && !valid && errors.length > 0;

  return (
    <div className={`ui-select-wrapper ui-select--${size} ${className}`.trim()}>
      {label && (
        <label htmlFor={selectId} className="ui-select__label">
          {label}
          {required && <span className="ui-select__required">*</span>}
        </label>
      )}
      
      <select
        ref={ref}
        id={selectId}
        name={fieldId}
        value={value ?? (multiple ? [] : '')}
        onChange={handleChange}
        onFocus={handleFocus}
        onBlur={handleBlur}
        disabled={disabled}
        required={required}
        multiple={multiple}
        className={`ui-select ${hasError ? 'ui-select--error' : ''}`}
        aria-invalid={hasError}
        aria-describedby={`${helpText ? helpId : ''} ${hasError ? errorId : ''}`.trim() || undefined}
      >
        {placeholder && <option value="">{placeholder}</option>}
        {children}
      </select>
      
      {helpText && !hasError && (
        <span id={helpId} className="ui-select__help">{helpText}</span>
      )}
      
      {hasError && (
        <div id={errorId} className="ui-select__errors" role="alert">
          {errors.map((error, index) => (
            <span key={index} className="ui-select__error">{error}</span>
          ))}
        </div>
      )}
    </div>
  );
});

Select.displayName = 'Select';
```

### Task 4.4: Option & Optgroup Components

**Reference:** [MDN Option](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/option), [MDN Optgroup](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/optgroup)

```typescript
// src/components/forms/Option/Option.tsx
import React from 'react';

interface OptionProps {
  value: string;
  label?: string;
  disabled?: boolean;
  selected?: boolean;
  children?: React.ReactNode;
}

export const Option: React.FC<OptionProps> = ({
  value,
  label,
  disabled = false,
  selected,
  children
}) => (
  <option value={value} disabled={disabled} selected={selected} label={label}>
    {children || label}
  </option>
);

// src/components/forms/Optgroup/Optgroup.tsx
interface OptgroupProps {
  label: string;
  disabled?: boolean;
  children: React.ReactNode;
}

export const Optgroup: React.FC<OptgroupProps> = ({
  label,
  disabled = false,
  children
}) => (
  <optgroup label={label} disabled={disabled}>
    {children}
  </optgroup>
);
```

### Task 4.5: Button Component

**Reference:** [MDN Button Element](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/button)

```typescript
// src/components/forms/Button/Button.tsx
import React, { forwardRef, ReactNode } from 'react';
import './Button.scss';

type ButtonVariant = 'primary' | 'secondary' | 'success' | 'danger' | 'warning' | 'info' | 'light' | 'dark' | 'link' | 'outline-primary' | 'outline-secondary' | 'outline-danger';
type ButtonSize = 'sm' | 'md' | 'lg';
type ButtonType = 'button' | 'submit' | 'reset';

interface ButtonProps {
  type?: ButtonType;
  variant?: ButtonVariant;
  size?: ButtonSize;
  disabled?: boolean;
  loading?: boolean;
  block?: boolean;
  className?: string;
  onClick?: (event: React.MouseEvent<HTMLButtonElement>) => void;
  children: ReactNode;
  ariaLabel?: string;
  form?: string;
  name?: string;
  value?: string;
}

export const Button = forwardRef<HTMLButtonElement, ButtonProps>(({
  type = 'button',
  variant = 'primary',
  size = 'md',
  disabled = false,
  loading = false,
  block = false,
  className = '',
  onClick,
  children,
  ariaLabel,
  form,
  name,
  value
}, ref) => {
  const isDisabled = disabled || loading;

  const classes = [
    'ui-button',
    `ui-button--${variant}`,
    `ui-button--${size}`,
    block ? 'ui-button--block' : '',
    loading ? 'ui-button--loading' : '',
    className
  ].filter(Boolean).join(' ');

  return (
    <button
      ref={ref}
      type={type}
      className={classes}
      disabled={isDisabled}
      onClick={onClick}
      aria-label={ariaLabel}
      aria-busy={loading}
      form={form}
      name={name}
      value={value}
    >
      {loading && <span className="ui-button__spinner" aria-hidden="true" />}
      <span className={loading ? 'ui-button__content--hidden' : 'ui-button__content'}>
        {children}
      </span>
    </button>
  );
});

Button.displayName = 'Button';
```

```scss
// src/components/forms/Button/Button.scss
.ui-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: var(--spacing-2);
  padding: var(--spacing-2) var(--spacing-4);
  font-family: var(--font-family-base);
  font-size: var(--font-size-base);
  font-weight: var(--font-weight-medium);
  line-height: var(--line-height-base);
  text-decoration: none;
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  cursor: pointer;
  transition: all 0.15s ease-in-out;
  
  &:focus {
    outline: none;
    box-shadow: 0 0 0 3px rgba(13, 110, 253, 0.25);
  }
  
  &:disabled {
    opacity: 0.65;
    cursor: not-allowed;
  }

  // Primary variant
  &--primary {
    color: var(--color-white);
    background-color: var(--color-primary);
    border-color: var(--color-primary);
    
    &:hover:not(:disabled) {
      background-color: var(--color-primary-hover);
      border-color: var(--color-primary-hover);
    }
    
    &:active:not(:disabled) {
      background-color: var(--color-primary-active);
    }
  }
  
  // Secondary variant
  &--secondary {
    color: var(--color-white);
    background-color: var(--color-secondary);
    border-color: var(--color-secondary);
    
    &:hover:not(:disabled) {
      background-color: var(--color-secondary-hover);
    }
  }
  
  // Danger variant
  &--danger {
    color: var(--color-white);
    background-color: var(--color-danger);
    border-color: var(--color-danger);
    
    &:hover:not(:disabled) {
      background-color: #bb2d3b;
    }
  }
  
  // Outline variants
  &--outline-primary {
    color: var(--color-primary);
    background-color: transparent;
    border-color: var(--color-primary);
    
    &:hover:not(:disabled) {
      color: var(--color-white);
      background-color: var(--color-primary);
    }
  }
  
  // Size variants
  &--sm {
    padding: var(--spacing-1) var(--spacing-2);
    font-size: var(--font-size-sm);
  }
  
  &--lg {
    padding: var(--spacing-3) var(--spacing-5);
    font-size: var(--font-size-lg);
  }
  
  // Block variant
  &--block {
    display: flex;
    width: 100%;
  }
  
  // Loading state
  &--loading {
    position: relative;
  }
  
  &__spinner {
    width: 1em;
    height: 1em;
    border: 2px solid currentColor;
    border-right-color: transparent;
    border-radius: 50%;
    animation: spin 0.75s linear infinite;
  }
  
  &__content--hidden {
    visibility: hidden;
  }
}

@keyframes spin {
  to { transform: rotate(360deg); }
}
```

### Task 4.6: Fieldset & Legend Components

**Reference:** [MDN Fieldset](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/fieldset), [MDN Legend](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/legend)

```typescript
// src/components/forms/Fieldset/Fieldset.tsx
import React, { ReactNode } from 'react';
import './Fieldset.scss';

interface FieldsetProps {
  disabled?: boolean;
  className?: string;
  children: ReactNode;
  name?: string;
  form?: string;
}

export const Fieldset: React.FC<FieldsetProps> = ({
  disabled = false,
  className = '',
  children,
  name,
  form
}) => (
  <fieldset
    className={`ui-fieldset ${className}`.trim()}
    disabled={disabled}
    name={name}
    form={form}
  >
    {children}
  </fieldset>
);

// src/components/forms/Legend/Legend.tsx
interface LegendProps {
  className?: string;
  children: ReactNode;
}

export const Legend: React.FC<LegendProps> = ({
  className = '',
  children
}) => (
  <legend className={`ui-legend ${className}`.trim()}>
    {children}
  </legend>
);
```

```scss
// src/components/forms/Fieldset/Fieldset.scss
.ui-fieldset {
  border: 1px solid var(--color-border);
  border-radius: var(--radius-md);
  padding: var(--spacing-4);
  margin-bottom: var(--spacing-4);
  
  &:disabled {
    opacity: 0.6;
    
    .ui-input, .ui-select, .ui-button {
      pointer-events: none;
    }
  }
}

.ui-legend {
  font-size: var(--font-size-lg);
  font-weight: var(--font-weight-semibold);
  color: var(--color-gray-800);
  padding: 0 var(--spacing-2);
  margin-left: calc(var(--spacing-2) * -1);
}
```

### Task 4.7: Datalist & Output Components

**Reference:** [MDN Datalist](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/datalist), [MDN Output](https://developer.mozilla.org/en-US/docs/Web/HTML/Reference/Elements/output)

```typescript
// src/components/forms/Datalist/Datalist.tsx
import React, { ReactNode } from 'react';

interface DatalistProps {
  id: string;
  children: ReactNode;
}

export const Datalist: React.FC<DatalistProps> = ({ id, children }) => (
  <datalist id={id}>{children}</datalist>
);

// src/components/forms/Output/Output.tsx
interface OutputProps {
  htmlFor?: string;
  name?: string;
  form?: string;
  value?: string | number;
  className?: string;
  children?: ReactNode;
}

export const Output: React.FC<OutputProps> = ({
  htmlFor,
  name,
  form,
  value,
  className = '',
  children
}) => (
  <output
    htmlFor={htmlFor}
    name={name}
    form={form}
    className={`ui-output ${className}`.trim()}
  >
    {value ?? children}
  </output>
);
```

## Part 5: Specialized Input Components

### Task 5.1: Checkbox & Radio Components

```typescript
// src/components/forms/Checkbox/Checkbox.tsx
import React, { forwardRef, useId } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import './Checkbox.scss';

interface CheckboxProps {
  fieldId: string;
  label: string;
  value?: string;
  disabled?: boolean;
  className?: string;
  onChange?: (checked: boolean) => void;
}

export const Checkbox = forwardRef<HTMLInputElement, CheckboxProps>(({
  fieldId,
  label,
  value: checkValue,
  disabled = false,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  const uniqueId = useId();
  const inputId = `${formId}-${fieldId}-${uniqueId}`;
  
  const { value, onChange } = useField({ formId, fieldId, defaultValue: false });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const checked = e.target.checked;
    onChange(checkValue ? (checked ? checkValue : '') : checked);
    customOnChange?.(checked);
  };

  const isChecked = checkValue ? value === checkValue : Boolean(value);

  return (
    <div className={`ui-checkbox ${className}`.trim()}>
      <input
        ref={ref}
        type="checkbox"
        id={inputId}
        name={fieldId}
        checked={isChecked}
        onChange={handleChange}
        disabled={disabled}
        className="ui-checkbox__input"
        value={checkValue}
      />
      <label htmlFor={inputId} className="ui-checkbox__label">
        <span className="ui-checkbox__box" aria-hidden="true">
          <svg className="ui-checkbox__check" viewBox="0 0 12 10">
            <polyline points="1.5 6 4.5 9 10.5 1" />
          </svg>
        </span>
        {label}
      </label>
    </div>
  );
});

Checkbox.displayName = 'Checkbox';
```

```typescript
// src/components/forms/RadioGroup/RadioGroup.tsx
import React, { createContext, useContext, useId } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import './RadioGroup.scss';

interface RadioContextValue {
  name: string;
  value: any;
  onChange: (value: any) => void;
  disabled: boolean;
}

const RadioContext = createContext<RadioContextValue | null>(null);

interface RadioGroupProps {
  fieldId: string;
  label?: string;
  disabled?: boolean;
  className?: string;
  children: React.ReactNode;
  validate?: (value: any) => string[];
  onChange?: (value: any) => void;
}

export const RadioGroup: React.FC<RadioGroupProps> = ({
  fieldId,
  label,
  disabled = false,
  className = '',
  children,
  validate,
  onChange: customOnChange
}) => {
  const { formId } = useFormContext();
  const { value, errors, touched, valid, onChange } = useField({ 
    formId, 
    fieldId, 
    validate 
  });
  
  const handleChange = (newValue: any) => {
    onChange(newValue);
    customOnChange?.(newValue);
  };

  const hasError = touched && !valid && errors.length > 0;

  return (
    <RadioContext.Provider value={{ name: fieldId, value, onChange: handleChange, disabled }}>
      <fieldset 
        className={`ui-radio-group ${hasError ? 'ui-radio-group--error' : ''} ${className}`.trim()}
        role="radiogroup"
        aria-invalid={hasError}
      >
        {label && <legend className="ui-radio-group__label">{label}</legend>}
        <div className="ui-radio-group__options">{children}</div>
        {hasError && (
          <div className="ui-radio-group__errors" role="alert">
            {errors.map((error, i) => <span key={i}>{error}</span>)}
          </div>
        )}
      </fieldset>
    </RadioContext.Provider>
  );
};

// Radio component
interface RadioProps {
  value: string;
  label: string;
  disabled?: boolean;
}

export const Radio: React.FC<RadioProps> = ({
  value: radioValue,
  label,
  disabled: radioDisabled = false
}) => {
  const context = useContext(RadioContext);
  if (!context) throw new Error('Radio must be used within RadioGroup');
  
  const uniqueId = useId();
  const { name, value, onChange, disabled: groupDisabled } = context;
  const isDisabled = radioDisabled || groupDisabled;
  const isChecked = value === radioValue;

  return (
    <label className={`ui-radio ${isDisabled ? 'ui-radio--disabled' : ''}`}>
      <input
        type="radio"
        name={name}
        value={radioValue}
        checked={isChecked}
        onChange={() => onChange(radioValue)}
        disabled={isDisabled}
        className="ui-radio__input"
      />
      <span className="ui-radio__circle" aria-hidden="true" />
      <span className="ui-radio__label">{label}</span>
    </label>
  );
};
```

### Task 5.2: SSN Input Component

```typescript
// src/components/forms/SSNInput/SSNInput.tsx
import React, { forwardRef, useCallback } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import { Input } from '../Input/Input';
import './SSNInput.scss';

interface SSNInputProps {
  fieldId: string;
  label?: string;
  helpText?: string;
  disabled?: boolean;
  required?: boolean;
  masked?: boolean;
  className?: string;
  onChange?: (value: string) => void;
}

const formatSSN = (value: string, masked: boolean): string => {
  const digits = value.replace(/\D/g, '').slice(0, 9);
  if (digits.length <= 3) return digits;
  if (digits.length <= 5) return `${digits.slice(0, 3)}-${digits.slice(3)}`;
  const formatted = `${digits.slice(0, 3)}-${digits.slice(3, 5)}-${digits.slice(5)}`;
  if (masked && digits.length === 9) {
    return `***-**-${digits.slice(5)}`;
  }
  return formatted;
};

const validateSSN = (value: string): string[] => {
  const digits = value.replace(/\D/g, '');
  if (digits.length === 0) return [];
  if (digits.length !== 9) return ['SSN must be 9 digits'];
  if (/^0{3}|^666|^9/.test(digits)) return ['Invalid SSN format'];
  return [];
};

export const SSNInput = forwardRef<HTMLInputElement, SSNInputProps>(({
  fieldId,
  label = 'Social Security Number',
  helpText = 'Format: XXX-XX-XXXX',
  disabled = false,
  required = false,
  masked = false,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  const { value, onChange, errors } = useField({
    formId,
    fieldId,
    validate: validateSSN
  });

  const handleChange = useCallback((newValue: string) => {
    const digits = newValue.replace(/\D/g, '').slice(0, 9);
    onChange(digits);
    customOnChange?.(digits);
  }, [onChange, customOnChange]);

  return (
    <div className={`ui-ssn-input ${className}`.trim()}>
      <Input
        ref={ref}
        fieldId={fieldId}
        type="text"
        label={label}
        helpText={helpText}
        placeholder="XXX-XX-XXXX"
        disabled={disabled}
        required={required}
        maxLength={11}
        autoComplete="off"
        inputMode="numeric"
        validate={validateSSN}
      />
    </div>
  );
});

SSNInput.displayName = 'SSNInput';
```

### Task 5.3: EIN Input Component

```typescript
// src/components/forms/EINInput/EINInput.tsx
import React, { forwardRef, useCallback } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import './EINInput.scss';

interface EINInputProps {
  fieldId: string;
  label?: string;
  disabled?: boolean;
  required?: boolean;
  className?: string;
  onChange?: (value: string) => void;
}

const formatEIN = (value: string): string => {
  const digits = value.replace(/\D/g, '').slice(0, 9);
  if (digits.length <= 2) return digits;
  return `${digits.slice(0, 2)}-${digits.slice(2)}`;
};

const validateEIN = (value: string): string[] => {
  const digits = value.replace(/\D/g, '');
  if (digits.length === 0) return [];
  if (digits.length !== 9) return ['EIN must be 9 digits'];
  return [];
};

export const EINInput = forwardRef<HTMLInputElement, EINInputProps>(({
  fieldId,
  label = 'Employer Identification Number',
  disabled = false,
  required = false,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  const { value, onChange, touched, errors, valid } = useField({
    formId,
    fieldId,
    validate: validateEIN
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const digits = e.target.value.replace(/\D/g, '').slice(0, 9);
    onChange(digits);
    customOnChange?.(digits);
  };

  const hasError = touched && !valid;

  return (
    <div className={`ui-ein-input ${className}`.trim()}>
      <label className="ui-ein-input__label">
        {label}
        {required && <span className="ui-ein-input__required">*</span>}
      </label>
      <input
        ref={ref}
        type="text"
        value={formatEIN(value || '')}
        onChange={handleChange}
        placeholder="XX-XXXXXXX"
        disabled={disabled}
        required={required}
        maxLength={10}
        inputMode="numeric"
        className={`ui-input ${hasError ? 'ui-input--error' : ''}`}
        aria-invalid={hasError}
      />
      {hasError && (
        <div className="ui-ein-input__errors" role="alert">
          {errors.map((err, i) => <span key={i}>{err}</span>)}
        </div>
      )}
    </div>
  );
});

EINInput.displayName = 'EINInput';
```

### Task 5.4: DOB Input Component

```typescript
// src/components/forms/DOBInput/DOBInput.tsx
import React, { forwardRef, useCallback, useId } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import './DOBInput.scss';

interface DOBInputProps {
  fieldId: string;
  label?: string;
  disabled?: boolean;
  required?: boolean;
  minAge?: number;
  maxAge?: number;
  className?: string;
  onChange?: (value: { month: string; day: string; year: string }) => void;
}

interface DOBValue {
  month: string;
  day: string;
  year: string;
}

const validateDOB = (value: DOBValue, minAge?: number, maxAge?: number): string[] => {
  const errors: string[] = [];
  const { month, day, year } = value || {};
  
  if (!month && !day && !year) return [];
  
  const m = parseInt(month, 10);
  const d = parseInt(day, 10);
  const y = parseInt(year, 10);
  
  if (m < 1 || m > 12) errors.push('Invalid month');
  if (d < 1 || d > 31) errors.push('Invalid day');
  if (y < 1900 || y > new Date().getFullYear()) errors.push('Invalid year');
  
  if (errors.length === 0 && month && day && year) {
    const dob = new Date(y, m - 1, d);
    const today = new Date();
    let age = today.getFullYear() - dob.getFullYear();
    const monthDiff = today.getMonth() - dob.getMonth();
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
      age--;
    }
    
    if (minAge && age < minAge) errors.push(`Must be at least ${minAge} years old`);
    if (maxAge && age > maxAge) errors.push(`Must be under ${maxAge} years old`);
  }
  
  return errors;
};

export const DOBInput = forwardRef<HTMLInputElement, DOBInputProps>(({
  fieldId,
  label = 'Date of Birth',
  disabled = false,
  required = false,
  minAge,
  maxAge,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  const uniqueId = useId();
  
  const validate = useCallback(
    (value: DOBValue) => validateDOB(value, minAge, maxAge),
    [minAge, maxAge]
  );
  
  const { value, onChange, touched, errors, valid } = useField({
    formId,
    fieldId,
    defaultValue: { month: '', day: '', year: '' },
    validate
  });

  const handleFieldChange = (field: keyof DOBValue) => (e: React.ChangeEvent<HTMLInputElement>) => {
    const newValue = { ...value, [field]: e.target.value };
    onChange(newValue);
    customOnChange?.(newValue);
  };

  const hasError = touched && !valid;

  return (
    <div className={`ui-dob-input ${className}`.trim()}>
      <label className="ui-dob-input__label">
        {label}
        {required && <span className="ui-dob-input__required">*</span>}
      </label>
      
      <div className="ui-dob-input__fields">
        <div className="ui-dob-input__field">
          <label htmlFor={`${uniqueId}-month`}>Month</label>
          <input
            id={`${uniqueId}-month`}
            type="text"
            value={value?.month || ''}
            onChange={handleFieldChange('month')}
            placeholder="MM"
            maxLength={2}
            inputMode="numeric"
            disabled={disabled}
            className={`ui-input ${hasError ? 'ui-input--error' : ''}`}
          />
        </div>
        
        <div className="ui-dob-input__field">
          <label htmlFor={`${uniqueId}-day`}>Day</label>
          <input
            id={`${uniqueId}-day`}
            type="text"
            value={value?.day || ''}
            onChange={handleFieldChange('day')}
            placeholder="DD"
            maxLength={2}
            inputMode="numeric"
            disabled={disabled}
            className={`ui-input ${hasError ? 'ui-input--error' : ''}`}
          />
        </div>
        
        <div className="ui-dob-input__field ui-dob-input__field--year">
          <label htmlFor={`${uniqueId}-year`}>Year</label>
          <input
            ref={ref}
            id={`${uniqueId}-year`}
            type="text"
            value={value?.year || ''}
            onChange={handleFieldChange('year')}
            placeholder="YYYY"
            maxLength={4}
            inputMode="numeric"
            disabled={disabled}
            className={`ui-input ${hasError ? 'ui-input--error' : ''}`}
          />
        </div>
      </div>
      
      {hasError && (
        <div className="ui-dob-input__errors" role="alert">
          {errors.map((err, i) => <span key={i}>{err}</span>)}
        </div>
      )}
    </div>
  );
});

DOBInput.displayName = 'DOBInput';
```

### Task 5.5: ZipCode, Percent, Address, and Name Input Components

```typescript
// src/components/forms/ZipCodeInput/ZipCodeInput.tsx
import React, { forwardRef } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';

interface ZipCodeInputProps {
  fieldId: string;
  label?: string;
  extended?: boolean; // Allow ZIP+4 format
  disabled?: boolean;
  required?: boolean;
  className?: string;
  onChange?: (value: string) => void;
}

const formatZip = (value: string, extended: boolean): string => {
  const digits = value.replace(/\D/g, '').slice(0, extended ? 9 : 5);
  if (!extended || digits.length <= 5) return digits;
  return `${digits.slice(0, 5)}-${digits.slice(5)}`;
};

const validateZip = (value: string, extended: boolean): string[] => {
  const digits = value.replace(/\D/g, '');
  if (!digits) return [];
  if (digits.length !== 5 && (!extended || digits.length !== 9)) {
    return [`ZIP code must be ${extended ? '5 or 9' : '5'} digits`];
  }
  return [];
};

export const ZipCodeInput = forwardRef<HTMLInputElement, ZipCodeInputProps>(({
  fieldId,
  label = 'ZIP Code',
  extended = false,
  disabled = false,
  required = false,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  const { value, onChange, touched, errors, valid } = useField({
    formId,
    fieldId,
    validate: (v) => validateZip(v, extended)
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const digits = e.target.value.replace(/\D/g, '').slice(0, extended ? 9 : 5);
    onChange(digits);
    customOnChange?.(digits);
  };

  const hasError = touched && !valid;

  return (
    <div className={`ui-zip-input ${className}`.trim()}>
      <label className="ui-input__label">
        {label}
        {required && <span className="ui-input__required">*</span>}
      </label>
      <input
        ref={ref}
        type="text"
        value={formatZip(value || '', extended)}
        onChange={handleChange}
        placeholder={extended ? 'XXXXX-XXXX' : 'XXXXX'}
        maxLength={extended ? 10 : 5}
        inputMode="numeric"
        disabled={disabled}
        required={required}
        className={`ui-input ${hasError ? 'ui-input--error' : ''}`}
        aria-invalid={hasError}
      />
      {hasError && (
        <div className="ui-input__errors" role="alert">
          {errors.map((err, i) => <span key={i}>{err}</span>)}
        </div>
      )}
    </div>
  );
});

ZipCodeInput.displayName = 'ZipCodeInput';
```

```typescript
// src/components/forms/PercentInput/PercentInput.tsx
import React, { forwardRef } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';

interface PercentInputProps {
  fieldId: string;
  label?: string;
  min?: number;
  max?: number;
  decimals?: number;
  disabled?: boolean;
  required?: boolean;
  className?: string;
  onChange?: (value: number) => void;
}

export const PercentInput = forwardRef<HTMLInputElement, PercentInputProps>(({
  fieldId,
  label = 'Percentage',
  min = 0,
  max = 100,
  decimals = 2,
  disabled = false,
  required = false,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  
  const validate = (value: number): string[] => {
    if (value === null || value === undefined) return [];
    if (value < min) return [`Must be at least ${min}%`];
    if (value > max) return [`Must be at most ${max}%`];
    return [];
  };
  
  const { value, onChange, touched, errors, valid } = useField({
    formId,
    fieldId,
    defaultValue: '',
    validate
  });

  const handleChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    const numValue = parseFloat(e.target.value);
    const rounded = isNaN(numValue) ? '' : Number(numValue.toFixed(decimals));
    onChange(rounded);
    if (typeof rounded === 'number') customOnChange?.(rounded);
  };

  const hasError = touched && !valid;

  return (
    <div className={`ui-percent-input ${className}`.trim()}>
      <label className="ui-input__label">
        {label}
        {required && <span className="ui-input__required">*</span>}
      </label>
      <div className="ui-percent-input__wrapper">
        <input
          ref={ref}
          type="number"
          value={value}
          onChange={handleChange}
          min={min}
          max={max}
          step={Math.pow(10, -decimals)}
          disabled={disabled}
          required={required}
          className={`ui-input ${hasError ? 'ui-input--error' : ''}`}
          aria-invalid={hasError}
        />
        <span className="ui-percent-input__symbol">%</span>
      </div>
      {hasError && (
        <div className="ui-input__errors" role="alert">
          {errors.map((err, i) => <span key={i}>{err}</span>)}
        </div>
      )}
    </div>
  );
});

PercentInput.displayName = 'PercentInput';
```

```typescript
// src/components/forms/AddressInput/AddressInput.tsx
import React, { forwardRef, useId } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import { Select } from '../Select/Select';
import { Option } from '../Option/Option';
import { Input } from '../Input/Input';
import './AddressInput.scss';

interface AddressValue {
  street1: string;
  street2: string;
  city: string;
  state: string;
  zipCode: string;
  country: string;
}

interface AddressInputProps {
  fieldId: string;
  label?: string;
  disabled?: boolean;
  required?: boolean;
  showStreet2?: boolean;
  showCountry?: boolean;
  className?: string;
  onChange?: (value: AddressValue) => void;
}

const US_STATES = [
  { value: 'AL', label: 'Alabama' }, { value: 'AK', label: 'Alaska' },
  { value: 'AZ', label: 'Arizona' }, { value: 'AR', label: 'Arkansas' },
  { value: 'CA', label: 'California' }, { value: 'CO', label: 'Colorado' },
  // ... add all states
  { value: 'WY', label: 'Wyoming' }
];

export const AddressInput = forwardRef<HTMLInputElement, AddressInputProps>(({
  fieldId,
  label = 'Address',
  disabled = false,
  required = false,
  showStreet2 = true,
  showCountry = false,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  const uniqueId = useId();
  
  const defaultValue: AddressValue = {
    street1: '', street2: '', city: '', state: '', zipCode: '', country: 'US'
  };
  
  const { value, onChange } = useField({
    formId,
    fieldId,
    defaultValue
  });

  const handleFieldChange = (field: keyof AddressValue) => (newValue: string) => {
    const updated = { ...value, [field]: newValue };
    onChange(updated);
    customOnChange?.(updated);
  };

  return (
    <fieldset className={`ui-address-input ${className}`.trim()} disabled={disabled}>
      {label && <legend className="ui-address-input__label">{label}</legend>}
      
      <Input
        ref={ref}
        fieldId={`${fieldId}.street1`}
        label="Street Address"
        required={required}
        onChange={(v) => handleFieldChange('street1')(v)}
      />
      
      {showStreet2 && (
        <Input
          fieldId={`${fieldId}.street2`}
          label="Apt, Suite, Unit (optional)"
          onChange={(v) => handleFieldChange('street2')(v)}
        />
      )}
      
      <div className="ui-address-input__row">
        <Input
          fieldId={`${fieldId}.city`}
          label="City"
          required={required}
          onChange={(v) => handleFieldChange('city')(v)}
        />
        
        <Select
          fieldId={`${fieldId}.state`}
          label="State"
          required={required}
          placeholder="Select state"
          onChange={(v) => handleFieldChange('state')(v)}
        >
          {US_STATES.map(state => (
            <Option key={state.value} value={state.value}>{state.label}</Option>
          ))}
        </Select>
        
        <Input
          fieldId={`${fieldId}.zipCode`}
          label="ZIP Code"
          required={required}
          maxLength={10}
          onChange={(v) => handleFieldChange('zipCode')(v)}
        />
      </div>
      
      {showCountry && (
        <Select
          fieldId={`${fieldId}.country`}
          label="Country"
          onChange={(v) => handleFieldChange('country')(v)}
        >
          <Option value="US">United States</Option>
          <Option value="CA">Canada</Option>
        </Select>
      )}
    </fieldset>
  );
});

AddressInput.displayName = 'AddressInput';
```

```typescript
// src/components/forms/NameInput/NameInput.tsx
import React, { forwardRef, useId } from 'react';
import { useFormContext } from '../Form/Form';
import { useField } from '../../../hooks/useField';
import { Input } from '../Input/Input';
import { Select } from '../Select/Select';
import { Option } from '../Option/Option';
import './NameInput.scss';

interface NameValue {
  prefix?: string;
  firstName: string;
  middleName?: string;
  lastName: string;
  suffix?: string;
}

interface NameInputProps {
  fieldId: string;
  label?: string;
  disabled?: boolean;
  required?: boolean;
  showPrefix?: boolean;
  showMiddle?: boolean;
  showSuffix?: boolean;
  className?: string;
  onChange?: (value: NameValue) => void;
}

const PREFIXES = ['Mr.', 'Mrs.', 'Ms.', 'Miss', 'Dr.', 'Prof.'];
const SUFFIXES = ['Jr.', 'Sr.', 'II', 'III', 'IV', 'MD', 'PhD', 'Esq.'];

export const NameInput = forwardRef<HTMLInputElement, NameInputProps>(({
  fieldId,
  label = 'Full Name',
  disabled = false,
  required = false,
  showPrefix = false,
  showMiddle = false,
  showSuffix = false,
  className = '',
  onChange: customOnChange
}, ref) => {
  const { formId } = useFormContext();
  
  const defaultValue: NameValue = {
    prefix: '', firstName: '', middleName: '', lastName: '', suffix: ''
  };
  
  const { value, onChange } = useField({
    formId,
    fieldId,
    defaultValue
  });

  const handleFieldChange = (field: keyof NameValue) => (newValue: string) => {
    const updated = { ...value, [field]: newValue };
    onChange(updated);
    customOnChange?.(updated);
  };

  return (
    <fieldset className={`ui-name-input ${className}`.trim()} disabled={disabled}>
      {label && <legend className="ui-name-input__label">{label}</legend>}
      
      <div className="ui-name-input__row">
        {showPrefix && (
          <Select
            fieldId={`${fieldId}.prefix`}
            label="Prefix"
            placeholder="--"
            onChange={(v) => handleFieldChange('prefix')(v)}
          >
            {PREFIXES.map(p => <Option key={p} value={p}>{p}</Option>)}
          </Select>
        )}
        
        <Input
          ref={ref}
          fieldId={`${fieldId}.firstName`}
          label="First Name"
          required={required}
          onChange={(v) => handleFieldChange('firstName')(v)}
        />
        
        {showMiddle && (
          <Input
            fieldId={`${fieldId}.middleName`}
            label="Middle Name"
            onChange={(v) => handleFieldChange('middleName')(v)}
          />
        )}
        
        <Input
          fieldId={`${fieldId}.lastName`}
          label="Last Name"
          required={required}
          onChange={(v) => handleFieldChange('lastName')(v)}
        />
        
        {showSuffix && (
          <Select
            fieldId={`${fieldId}.suffix`}
            label="Suffix"
            placeholder="--"
            onChange={(v) => handleFieldChange('suffix')(v)}
          >
            {SUFFIXES.map(s => <Option key={s} value={s}>{s}</Option>)}
          </Select>
        )}
      </div>
    </fieldset>
  );
});

NameInput.displayName = 'NameInput';
```

## Part 6: Display Components

### Task 6.1: Card Component

**Reference:** [React Bootstrap Cards](https://react-bootstrap.netlify.app/docs/components/cards/)

```typescript
// src/components/display/Card/Card.tsx
import React, { ReactNode } from 'react';
import './Card.scss';

interface CardProps {
  className?: string;
  children: ReactNode;
  variant?: 'default' | 'primary' | 'secondary' | 'success' | 'danger' | 'warning' | 'info';
  border?: boolean;
  shadow?: 'none' | 'sm' | 'md' | 'lg';
}

interface CardHeaderProps {
  className?: string;
  children: ReactNode;
}

interface CardBodyProps {
  className?: string;
  children: ReactNode;
}

interface CardFooterProps {
  className?: string;
  children: ReactNode;
}

interface CardTitleProps {
  as?: 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6';
  className?: string;
  children: ReactNode;
}

interface CardTextProps {
  className?: string;
  children: ReactNode;
}

interface CardImageProps {
  src: string;
  alt: string;
  position?: 'top' | 'bottom' | 'overlay';
  className?: string;
}

export const Card: React.FC<CardProps> & {
  Header: React.FC<CardHeaderProps>;
  Body: React.FC<CardBodyProps>;
  Footer: React.FC<CardFooterProps>;
  Title: React.FC<CardTitleProps>;
  Text: React.FC<CardTextProps>;
  Image: React.FC<CardImageProps>;
} = ({
  className = '',
  children,
  variant = 'default',
  border = true,
  shadow = 'sm'
}) => (
  <div className={`ui-card ui-card--${variant} ui-card--shadow-${shadow} ${border ? 'ui-card--border' : ''} ${className}`.trim()}>
    {children}
  </div>
);

Card.Header = ({ className = '', children }) => (
  <div className={`ui-card__header ${className}`.trim()}>{children}</div>
);

Card.Body = ({ className = '', children }) => (
  <div className={`ui-card__body ${className}`.trim()}>{children}</div>
);

Card.Footer = ({ className = '', children }) => (
  <div className={`ui-card__footer ${className}`.trim()}>{children}</div>
);

Card.Title = ({ as: Tag = 'h5', className = '', children }) => (
  <Tag className={`ui-card__title ${className}`.trim()}>{children}</Tag>
);

Card.Text = ({ className = '', children }) => (
  <p className={`ui-card__text ${className}`.trim()}>{children}</p>
);

Card.Image = ({ src, alt, position = 'top', className = '' }) => (
  <img 
    src={src} 
    alt={alt} 
    className={`ui-card__image ui-card__image--${position} ${className}`.trim()} 
  />
);

Card.Header.displayName = 'Card.Header';
Card.Body.displayName = 'Card.Body';
Card.Footer.displayName = 'Card.Footer';
Card.Title.displayName = 'Card.Title';
Card.Text.displayName = 'Card.Text';
Card.Image.displayName = 'Card.Image';
```

```scss
// src/components/display/Card/Card.scss
.ui-card {
  display: flex;
  flex-direction: column;
  background-color: var(--color-white);
  border-radius: var(--radius-md);
  overflow: hidden;
  
  &--border {
    border: 1px solid var(--color-border);
  }
  
  &--shadow-sm { box-shadow: var(--shadow-sm); }
  &--shadow-md { box-shadow: var(--shadow-md); }
  &--shadow-lg { box-shadow: var(--shadow-lg); }
  
  &--primary { border-color: var(--color-primary); }
  &--success { border-color: var(--color-success); }
  &--danger { border-color: var(--color-danger); }
  &--warning { border-color: var(--color-warning); }
  
  &__header {
    padding: var(--spacing-4);
    background-color: var(--color-gray-100);
    border-bottom: 1px solid var(--color-border);
  }
  
  &__body {
    padding: var(--spacing-4);
    flex: 1;
  }
  
  &__footer {
    padding: var(--spacing-4);
    background-color: var(--color-gray-100);
    border-top: 1px solid var(--color-border);
  }
  
  &__title {
    margin: 0 0 var(--spacing-2);
    font-weight: var(--font-weight-semibold);
  }
  
  &__text {
    margin: 0;
    color: var(--color-gray-700);
    
    &:not(:last-child) {
      margin-bottom: var(--spacing-3);
    }
  }
  
  &__image {
    width: 100%;
    object-fit: cover;
    
    &--top { border-radius: var(--radius-md) var(--radius-md) 0 0; }
    &--bottom { border-radius: 0 0 var(--radius-md) var(--radius-md); }
  }
}
```

### Task 6.2: Alert Component

**Reference:** [React Bootstrap Alerts](https://react-bootstrap.netlify.app/docs/components/alerts)

```typescript
// src/components/feedback/Alert/Alert.tsx
import React, { useState, ReactNode } from 'react';
import './Alert.scss';

type AlertVariant = 'primary' | 'secondary' | 'success' | 'danger' | 'warning' | 'info' | 'light' | 'dark';

interface AlertProps {
  variant?: AlertVariant;
  dismissible?: boolean;
  show?: boolean;
  onClose?: () => void;
  className?: string;
  children: ReactNode;
  icon?: ReactNode;
}

interface AlertHeadingProps {
  as?: 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6';
  className?: string;
  children: ReactNode;
}

interface AlertLinkProps {
  href: string;
  className?: string;
  children: ReactNode;
  onClick?: (e: React.MouseEvent) => void;
}

export const Alert: React.FC<AlertProps> & {
  Heading: React.FC<AlertHeadingProps>;
  Link: React.FC<AlertLinkProps>;
} = ({
  variant = 'primary',
  dismissible = false,
  show = true,
  onClose,
  className = '',
  children,
  icon
}) => {
  const [isVisible, setIsVisible] = useState(show);

  if (!isVisible && !show) return null;

  const handleClose = () => {
    setIsVisible(false);
    onClose?.();
  };

  return (
    <div
      className={`ui-alert ui-alert--${variant} ${className}`.trim()}
      role="alert"
    >
      {icon && <span className="ui-alert__icon">{icon}</span>}
      <div className="ui-alert__content">{children}</div>
      {dismissible && (
        <button
          type="button"
          className="ui-alert__close"
          onClick={handleClose}
          aria-label="Close alert"
        >
          <span aria-hidden="true">&times;</span>
        </button>
      )}
    </div>
  );
};

Alert.Heading = ({ as: Tag = 'h4', className = '', children }) => (
  <Tag className={`ui-alert__heading ${className}`.trim()}>{children}</Tag>
);

Alert.Link = ({ href, className = '', children, onClick }) => (
  <a href={href} className={`ui-alert__link ${className}`.trim()} onClick={onClick}>
    {children}
  </a>
);

Alert.Heading.displayName = 'Alert.Heading';
Alert.Link.displayName = 'Alert.Link';
```

```scss
// src/components/feedback/Alert/Alert.scss
.ui-alert {
  display: flex;
  align-items: flex-start;
  gap: var(--spacing-3);
  padding: var(--spacing-4);
  border: 1px solid transparent;
  border-radius: var(--radius-md);
  
  &--primary {
    color: #084298;
    background-color: #cfe2ff;
    border-color: #b6d4fe;
  }
  
  &--success {
    color: #0f5132;
    background-color: #d1e7dd;
    border-color: #badbcc;
  }
  
  &--danger {
    color: #842029;
    background-color: #f8d7da;
    border-color: #f5c2c7;
  }
  
  &--warning {
    color: #664d03;
    background-color: #fff3cd;
    border-color: #ffecb5;
  }
  
  &--info {
    color: #055160;
    background-color: #cff4fc;
    border-color: #b6effb;
  }
  
  &__icon {
    flex-shrink: 0;
    font-size: 1.25rem;
  }
  
  &__content {
    flex: 1;
  }
  
  &__heading {
    margin: 0 0 var(--spacing-2);
    font-weight: var(--font-weight-semibold);
    color: inherit;
  }
  
  &__link {
    color: inherit;
    font-weight: var(--font-weight-semibold);
    text-decoration: underline;
    
    &:hover {
      text-decoration: none;
    }
  }
  
  &__close {
    padding: 0;
    background: none;
    border: none;
    font-size: 1.5rem;
    line-height: 1;
    color: inherit;
    opacity: 0.5;
    cursor: pointer;
    
    &:hover {
      opacity: 0.75;
    }
  }
}
```

### Task 6.3: Modal Component

**Reference:** [React Bootstrap Modal](https://react-bootstrap.netlify.app/docs/components/modal)

```typescript
// src/components/feedback/Modal/Modal.tsx
import React, { useEffect, useRef, ReactNode } from 'react';
import { createPortal } from 'react-dom';
import './Modal.scss';

interface ModalProps {
  show: boolean;
  onHide: () => void;
  size?: 'sm' | 'md' | 'lg' | 'xl' | 'fullscreen';
  centered?: boolean;
  backdrop?: boolean | 'static';
  keyboard?: boolean;
  scrollable?: boolean;
  className?: string;
  children: ReactNode;
}

interface ModalHeaderProps {
  closeButton?: boolean;
  onHide?: () => void;
  className?: string;
  children: ReactNode;
}

interface ModalTitleProps {
  as?: 'h1' | 'h2' | 'h3' | 'h4' | 'h5' | 'h6';
  className?: string;
  children: ReactNode;
}

interface ModalBodyProps {
  className?: string;
  children: ReactNode;
}

interface ModalFooterProps {
  className?: string;
  children: ReactNode;
}

const ModalContext = React.createContext<{ onHide?: () => void }>({});

export const Modal: React.FC<ModalProps> & {
  Header: React.FC<ModalHeaderProps>;
  Title: React.FC<ModalTitleProps>;
  Body: React.FC<ModalBodyProps>;
  Footer: React.FC<ModalFooterProps>;
} = ({
  show,
  onHide,
  size = 'md',
  centered = false,
  backdrop = true,
  keyboard = true,
  scrollable = false,
  className = '',
  children
}) => {
  const modalRef = useRef<HTMLDivElement>(null);

  // Handle ESC key
  useEffect(() => {
    if (!show || !keyboard) return;
    
    const handleKeyDown = (e: KeyboardEvent) => {
      if (e.key === 'Escape') onHide();
    };
    
    document.addEventListener('keydown', handleKeyDown);
    return () => document.removeEventListener('keydown', handleKeyDown);
  }, [show, keyboard, onHide]);

  // Lock body scroll
  useEffect(() => {
    if (show) {
      document.body.style.overflow = 'hidden';
    } else {
      document.body.style.overflow = '';
    }
    return () => { document.body.style.overflow = ''; };
  }, [show]);

  // Focus trap
  useEffect(() => {
    if (show && modalRef.current) {
      modalRef.current.focus();
    }
  }, [show]);

  const handleBackdropClick = () => {
    if (backdrop !== 'static') onHide();
  };

  if (!show) return null;

  return createPortal(
    <ModalContext.Provider value={{ onHide }}>
      <div className="ui-modal-wrapper" aria-modal="true" role="dialog">
        {backdrop && (
          <div className="ui-modal__backdrop" onClick={handleBackdropClick} />
        )}
        <div
          ref={modalRef}
          className={`ui-modal ui-modal--${size} ${centered ? 'ui-modal--centered' : ''} ${scrollable ? 'ui-modal--scrollable' : ''} ${className}`.trim()}
          tabIndex={-1}
        >
          <div className="ui-modal__dialog">
            <div className="ui-modal__content">{children}</div>
          </div>
        </div>
      </div>
    </ModalContext.Provider>,
    document.body
  );
};

Modal.Header = ({ closeButton = false, onHide, className = '', children }) => {
  const context = React.useContext(ModalContext);
  const handleClose = onHide || context.onHide;

  return (
    <div className={`ui-modal__header ${className}`.trim()}>
      {children}
      {closeButton && (
        <button
          type="button"
          className="ui-modal__close"
          onClick={handleClose}
          aria-label="Close"
        >
          <span aria-hidden="true">&times;</span>
        </button>
      )}
    </div>
  );
};

Modal.Title = ({ as: Tag = 'h5', className = '', children }) => (
  <Tag className={`ui-modal__title ${className}`.trim()}>{children}</Tag>
);

Modal.Body = ({ className = '', children }) => (
  <div className={`ui-modal__body ${className}`.trim()}>{children}</div>
);

Modal.Footer = ({ className = '', children }) => (
  <div className={`ui-modal__footer ${className}`.trim()}>{children}</div>
);

Modal.Header.displayName = 'Modal.Header';
Modal.Title.displayName = 'Modal.Title';
Modal.Body.displayName = 'Modal.Body';
Modal.Footer.displayName = 'Modal.Footer';
```

```scss
// src/components/feedback/Modal/Modal.scss
.ui-modal-wrapper {
  position: fixed;
  inset: 0;
  z-index: 1050;
  display: flex;
  align-items: flex-start;
  justify-content: center;
  padding: var(--spacing-5);
  overflow-y: auto;
}

.ui-modal__backdrop {
  position: fixed;
  inset: 0;
  background-color: rgba(0, 0, 0, 0.5);
  z-index: -1;
}

.ui-modal {
  width: 100%;
  max-width: 500px;
  margin: var(--spacing-5) auto;
  
  &--sm { max-width: 300px; }
  &--lg { max-width: 800px; }
  &--xl { max-width: 1140px; }
  &--fullscreen { max-width: 100%; min-height: 100vh; margin: 0; }
  
  &--centered {
    margin: auto;
  }
  
  &--scrollable .ui-modal__body {
    max-height: 60vh;
    overflow-y: auto;
  }
}

.ui-modal__dialog {
  position: relative;
  width: 100%;
}

.ui-modal__content {
  display: flex;
  flex-direction: column;
  background-color: var(--color-white);
  border-radius: var(--radius-lg);
  box-shadow: var(--shadow-xl);
}

.ui-modal__header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: var(--spacing-4);
  border-bottom: 1px solid var(--color-border);
}

.ui-modal__title {
  margin: 0;
  font-weight: var(--font-weight-semibold);
}

.ui-modal__close {
  padding: 0;
  background: none;
  border: none;
  font-size: 1.5rem;
  cursor: pointer;
  opacity: 0.5;
  
  &:hover { opacity: 0.75; }
}

.ui-modal__body {
  padding: var(--spacing-4);
}

.ui-modal__footer {
  display: flex;
  justify-content: flex-end;
  gap: var(--spacing-2);
  padding: var(--spacing-4);
  border-top: 1px solid var(--color-border);
}
```

### Task 6.4: Toast Component

**Reference:** [React Bootstrap Toasts](https://react-bootstrap.netlify.app/docs/components/toasts)

```typescript
// src/components/feedback/Toast/Toast.tsx
import React, { useState, useEffect, ReactNode, createContext, useContext } from 'react';
import { createPortal } from 'react-dom';
import './Toast.scss';

type ToastVariant = 'default' | 'success' | 'danger' | 'warning' | 'info';
type ToastPosition = 'top-start' | 'top-center' | 'top-end' | 'bottom-start' | 'bottom-center' | 'bottom-end';

interface ToastProps {
  show: boolean;
  onClose: () => void;
  variant?: ToastVariant;
  autohide?: boolean;
  delay?: number;
  className?: string;
  children: ReactNode;
}

interface ToastHeaderProps {
  closeButton?: boolean;
  className?: string;
  children: ReactNode;
}

interface ToastBodyProps {
  className?: string;
  children: ReactNode;
}

// Toast Container for stacking toasts
interface ToastContainerProps {
  position?: ToastPosition;
  className?: string;
  children: ReactNode;
}

const ToastContext = createContext<{ onClose?: () => void }>({});

export const Toast: React.FC<ToastProps> & {
  Header: React.FC<ToastHeaderProps>;
  Body: React.FC<ToastBodyProps>;
  Container: React.FC<ToastContainerProps>;
} = ({
  show,
  onClose,
  variant = 'default',
  autohide = false,
  delay = 5000,
  className = '',
  children
}) => {
  useEffect(() => {
    if (show && autohide) {
      const timer = setTimeout(onClose, delay);
      return () => clearTimeout(timer);
    }
  }, [show, autohide, delay, onClose]);

  if (!show) return null;

  return (
    <ToastContext.Provider value={{ onClose }}>
      <div
        className={`ui-toast ui-toast--${variant} ${className}`.trim()}
        role="alert"
        aria-live="assertive"
        aria-atomic="true"
      >
        {children}
      </div>
    </ToastContext.Provider>
  );
};

Toast.Header = ({ closeButton = true, className = '', children }) => {
  const { onClose } = useContext(ToastContext);
  
  return (
    <div className={`ui-toast__header ${className}`.trim()}>
      <div className="ui-toast__header-content">{children}</div>
      {closeButton && (
        <button
          type="button"
          className="ui-toast__close"
          onClick={onClose}
          aria-label="Close"
        >
          <span aria-hidden="true">&times;</span>
        </button>
      )}
    </div>
  );
};

Toast.Body = ({ className = '', children }) => (
  <div className={`ui-toast__body ${className}`.trim()}>{children}</div>
);

Toast.Container = ({ position = 'top-end', className = '', children }) => {
  return createPortal(
    <div className={`ui-toast-container ui-toast-container--${position} ${className}`.trim()}>
      {children}
    </div>,
    document.body
  );
};

Toast.Header.displayName = 'Toast.Header';
Toast.Body.displayName = 'Toast.Body';
Toast.Container.displayName = 'Toast.Container';
```

### Task 6.5: Tabs Component

**Reference:** [React Bootstrap Tabs](https://react-bootstrap.netlify.app/docs/components/tabs)

```typescript
// src/components/navigation/Tabs/Tabs.tsx
import React, { useState, createContext, useContext, ReactNode, useId } from 'react';
import './Tabs.scss';

interface TabsContextValue {
  activeKey: string;
  setActiveKey: (key: string) => void;
  variant: 'tabs' | 'pills' | 'underline';
}

const TabsContext = createContext<TabsContextValue | null>(null);

interface TabsProps {
  defaultActiveKey?: string;
  activeKey?: string;
  onSelect?: (key: string) => void;
  variant?: 'tabs' | 'pills' | 'underline';
  className?: string;
  children: ReactNode;
}

interface TabProps {
  eventKey: string;
  title: ReactNode;
  disabled?: boolean;
  className?: string;
  children: ReactNode;
}

interface TabListProps {
  className?: string;
  children: ReactNode;
}

interface TabPanelProps {
  eventKey: string;
  className?: string;
  children: ReactNode;
}

export const Tabs: React.FC<TabsProps> & {
  Tab: React.FC<TabProps>;
  List: React.FC<TabListProps>;
  Panel: React.FC<TabPanelProps>;
} = ({
  defaultActiveKey = '',
  activeKey: controlledActiveKey,
  onSelect,
  variant = 'tabs',
  className = '',
  children
}) => {
  const [internalActiveKey, setInternalActiveKey] = useState(defaultActiveKey);
  const activeKey = controlledActiveKey ?? internalActiveKey;

  const setActiveKey = (key: string) => {
    if (controlledActiveKey === undefined) {
      setInternalActiveKey(key);
    }
    onSelect?.(key);
  };

  return (
    <TabsContext.Provider value={{ activeKey, setActiveKey, variant }}>
      <div className={`ui-tabs ui-tabs--${variant} ${className}`.trim()}>
        {children}
      </div>
    </TabsContext.Provider>
  );
};

Tabs.List = ({ className = '', children }) => {
  const context = useContext(TabsContext);
  if (!context) throw new Error('Tabs.List must be used within Tabs');

  return (
    <div className={`ui-tabs__list ${className}`.trim()} role="tablist">
      {children}
    </div>
  );
};

Tabs.Tab = ({ eventKey, title, disabled = false, className = '', children }) => {
  const context = useContext(TabsContext);
  if (!context) throw new Error('Tabs.Tab must be used within Tabs');
  
  const { activeKey, setActiveKey } = context;
  const isActive = activeKey === eventKey;
  const tabId = useId();

  return (
    <>
      <button
        type="button"
        role="tab"
        id={`tab-${tabId}`}
        aria-selected={isActive}
        aria-controls={`panel-${tabId}`}
        className={`ui-tabs__tab ${isActive ? 'ui-tabs__tab--active' : ''} ${disabled ? 'ui-tabs__tab--disabled' : ''} ${className}`.trim()}
        onClick={() => !disabled && setActiveKey(eventKey)}
        disabled={disabled}
        tabIndex={isActive ? 0 : -1}
      >
        {title}
      </button>
      {isActive && (
        <div
          role="tabpanel"
          id={`panel-${tabId}`}
          aria-labelledby={`tab-${tabId}`}
          className="ui-tabs__panel"
        >
          {children}
        </div>
      )}
    </>
  );
};

Tabs.Panel = ({ eventKey, className = '', children }) => {
  const context = useContext(TabsContext);
  if (!context) throw new Error('Tabs.Panel must be used within Tabs');
  
  const { activeKey } = context;
  const isActive = activeKey === eventKey;

  if (!isActive) return null;

  return (
    <div className={`ui-tabs__panel ${className}`.trim()} role="tabpanel">
      {children}
    </div>
  );
};

Tabs.List.displayName = 'Tabs.List';
Tabs.Tab.displayName = 'Tabs.Tab';
Tabs.Panel.displayName = 'Tabs.Panel';
```

### Task 6.6: Heading Component (H1-H7)

```typescript
// src/components/display/Heading/Heading.tsx
import React, { ReactNode } from 'react';
import './Heading.scss';

type HeadingLevel = 1 | 2 | 3 | 4 | 5 | 6 | 7;

interface HeadingProps {
  level: HeadingLevel;
  visualLevel?: HeadingLevel;
  className?: string;
  children: ReactNode;
  id?: string;
}

export const Heading: React.FC<HeadingProps> = ({
  level,
  visualLevel,
  className = '',
  children,
  id
}) => {
  const semanticLevel = Math.min(level, 6) as 1 | 2 | 3 | 4 | 5 | 6;
  const displayLevel = visualLevel || level;
  const Tag = `h${semanticLevel}` as keyof JSX.IntrinsicElements;

  return (
    <Tag 
      id={id}
      className={`ui-heading ui-heading--h${displayLevel} ${className}`.trim()}
    >
      {children}
    </Tag>
  );
};
```

```scss
// src/components/display/Heading/Heading.scss
.ui-heading {
  margin: 0 0 var(--spacing-3);
  font-family: var(--font-family-base);
  font-weight: var(--font-weight-semibold);
  line-height: var(--line-height-sm);
  color: var(--color-body-text);
  
  &--h1 { font-size: var(--font-size-h1); }
  &--h2 { font-size: var(--font-size-h2); }
  &--h3 { font-size: var(--font-size-h3); }
  &--h4 { font-size: var(--font-size-h4); }
  &--h5 { font-size: var(--font-size-h5); }
  &--h6 { font-size: var(--font-size-h6); }
  &--h7 { font-size: var(--font-size-h7); }
}
```

### Task 6.7: Help Popup & Markup Renderer

```typescript
// src/components/feedback/HelpPopup/HelpPopup.tsx
import React, { useState, useRef, useEffect, ReactNode } from 'react';
import './HelpPopup.scss';

interface HelpPopupProps {
  content: ReactNode;
  title?: string;
  trigger?: 'click' | 'hover';
  position?: 'top' | 'bottom' | 'left' | 'right';
  className?: string;
}

export const HelpPopup: React.FC<HelpPopupProps> = ({
  content,
  title,
  trigger = 'click',
  position = 'top',
  className = ''
}) => {
  const [isOpen, setIsOpen] = useState(false);
  const popupRef = useRef<HTMLDivElement>(null);
  const buttonRef = useRef<HTMLButtonElement>(null);

  useEffect(() => {
    if (!isOpen) return;
    
    const handleClickOutside = (e: MouseEvent) => {
      if (popupRef.current && !popupRef.current.contains(e.target as Node)) {
        setIsOpen(false);
      }
    };
    
    document.addEventListener('mousedown', handleClickOutside);
    return () => document.removeEventListener('mousedown', handleClickOutside);
  }, [isOpen]);

  const handleTrigger = () => {
    if (trigger === 'click') setIsOpen(!isOpen);
  };

  const handleMouseEnter = () => {
    if (trigger === 'hover') setIsOpen(true);
  };

  const handleMouseLeave = () => {
    if (trigger === 'hover') setIsOpen(false);
  };

  return (
    <span 
      className={`ui-help-popup ${className}`.trim()}
      onMouseEnter={handleMouseEnter}
      onMouseLeave={handleMouseLeave}
      ref={popupRef}
    >
      <button
        ref={buttonRef}
        type="button"
        className="ui-help-popup__trigger"
        onClick={handleTrigger}
        aria-expanded={isOpen}
        aria-haspopup="dialog"
      >
        <span className="ui-help-popup__icon">?</span>
      </button>
      
      {isOpen && (
        <div 
          className={`ui-help-popup__content ui-help-popup__content--${position}`}
          role="tooltip"
        >
          {title && <div className="ui-help-popup__title">{title}</div>}
          <div className="ui-help-popup__body">{content}</div>
        </div>
      )}
    </span>
  );
};

// src/components/display/MarkupRenderer/MarkupRenderer.tsx
interface MarkupRendererProps {
  content: string;
  allowedTags?: string[];
  className?: string;
}

export const MarkupRenderer: React.FC<MarkupRendererProps> = ({
  content,
  allowedTags = ['p', 'br', 'strong', 'em', 'a', 'ul', 'ol', 'li', 'span'],
  className = ''
}) => {
  // Simple sanitization - in production, use DOMPurify
  const sanitize = (html: string): string => {
    const tagPattern = allowedTags.join('|');
    const regex = new RegExp(`<(?!\/?(?:${tagPattern})\\b)[^>]+>`, 'gi');
    return html.replace(regex, '');
  };

  return (
    <div 
      className={`ui-markup ${className}`.trim()}
      dangerouslySetInnerHTML={{ __html: sanitize(content) }}
    />
  );
};
```

## Part 7: Layout Components

### Task 7.1: Responsive Container Components

Create container components that handle mobile, tablet, and desktop rendering using a mobile-first approach.

```typescript
// src/components/layout/containers/ElemContainer.tsx
import React, { ReactNode } from 'react';
import { useResponsive } from '../../../hooks/useResponsive';
import './Containers.scss';

interface ElemContainerProps {
  className?: string;
  children: ReactNode;
  fluid?: boolean;
  padding?: 'none' | 'sm' | 'md' | 'lg';
}

export const ElemContainer: React.FC<ElemContainerProps> = ({
  className = '',
  children,
  fluid = false,
  padding = 'md'
}) => (
  <div className={`ui-elem-container ${fluid ? 'ui-elem-container--fluid' : ''} ui-elem-container--p-${padding} ${className}`.trim()}>
    {children}
  </div>
);

// src/components/layout/containers/SectionContainer.tsx
interface SectionContainerProps {
  className?: string;
  children: ReactNode;
  as?: 'section' | 'article' | 'aside' | 'div';
  id?: string;
  ariaLabel?: string;
}

export const SectionContainer: React.FC<SectionContainerProps> = ({
  className = '',
  children,
  as: Tag = 'section',
  id,
  ariaLabel
}) => (
  <Tag 
    id={id}
    className={`ui-section-container ${className}`.trim()}
    aria-label={ariaLabel}
  >
    {children}
  </Tag>
);

// src/components/layout/containers/GroupContainer.tsx
interface GroupContainerProps {
  className?: string;
  children: ReactNode;
  direction?: 'row' | 'column';
  gap?: 'none' | 'sm' | 'md' | 'lg';
  wrap?: boolean;
  align?: 'start' | 'center' | 'end' | 'stretch';
  justify?: 'start' | 'center' | 'end' | 'between' | 'around';
}

export const GroupContainer: React.FC<GroupContainerProps> = ({
  className = '',
  children,
  direction = 'row',
  gap = 'md',
  wrap = false,
  align = 'start',
  justify = 'start'
}) => (
  <div 
    className={`ui-group-container ui-group-container--${direction} ui-group-container--gap-${gap} ui-group-container--align-${align} ui-group-container--justify-${justify} ${wrap ? 'ui-group-container--wrap' : ''} ${className}`.trim()}
  >
    {children}
  </div>
);

// src/components/layout/containers/PanelContainer.tsx
interface PanelContainerProps {
  className?: string;
  children: ReactNode;
  bordered?: boolean;
  shadowed?: boolean;
  rounded?: boolean;
  padding?: 'none' | 'sm' | 'md' | 'lg';
}

export const PanelContainer: React.FC<PanelContainerProps> = ({
  className = '',
  children,
  bordered = false,
  shadowed = false,
  rounded = true,
  padding = 'md'
}) => (
  <div 
    className={`ui-panel-container ui-panel-container--p-${padding} ${bordered ? 'ui-panel-container--bordered' : ''} ${shadowed ? 'ui-panel-container--shadowed' : ''} ${rounded ? 'ui-panel-container--rounded' : ''} ${className}`.trim()}
  >
    {children}
  </div>
);

// src/components/layout/containers/MainPanelContainer.tsx
interface MainPanelContainerProps {
  className?: string;
  children: ReactNode;
  sidebar?: ReactNode;
  sidebarPosition?: 'left' | 'right';
  sidebarWidth?: string;
  collapseSidebarOnMobile?: boolean;
}

export const MainPanelContainer: React.FC<MainPanelContainerProps> = ({
  className = '',
  children,
  sidebar,
  sidebarPosition = 'left',
  sidebarWidth = '280px',
  collapseSidebarOnMobile = true
}) => {
  const { isMobile } = useResponsive();
  const showSidebar = sidebar && (!collapseSidebarOnMobile || !isMobile);

  return (
    <div 
      className={`ui-main-panel-container ui-main-panel-container--sidebar-${sidebarPosition} ${className}`.trim()}
      style={{ '--sidebar-width': sidebarWidth } as React.CSSProperties}
    >
      {showSidebar && sidebarPosition === 'left' && (
        <aside className="ui-main-panel-container__sidebar">{sidebar}</aside>
      )}
      <main className="ui-main-panel-container__main">{children}</main>
      {showSidebar && sidebarPosition === 'right' && (
        <aside className="ui-main-panel-container__sidebar">{sidebar}</aside>
      )}
    </div>
  );
};

// src/components/layout/containers/PageBodyContainer.tsx
interface PageBodyContainerProps {
  className?: string;
  children: ReactNode;
  maxWidth?: 'sm' | 'md' | 'lg' | 'xl' | 'full';
  centered?: boolean;
}

export const PageBodyContainer: React.FC<PageBodyContainerProps> = ({
  className = '',
  children,
  maxWidth = 'lg',
  centered = true
}) => (
  <div 
    className={`ui-page-body-container ui-page-body-container--${maxWidth} ${centered ? 'ui-page-body-container--centered' : ''} ${className}`.trim()}
  >
    {children}
  </div>
);
```

```scss
// src/components/layout/containers/Containers.scss
// Element Container
.ui-elem-container {
  width: 100%;
  
  &--fluid { max-width: 100%; }
  &--p-none { padding: 0; }
  &--p-sm { padding: var(--spacing-2); }
  &--p-md { padding: var(--spacing-4); }
  &--p-lg { padding: var(--spacing-6); }
}

// Section Container
.ui-section-container {
  margin-bottom: var(--spacing-6);
  
  @media (min-width: $breakpoint-md) {
    margin-bottom: var(--spacing-8);
  }
}

// Group Container (Flexbox)
.ui-group-container {
  display: flex;
  
  &--row { flex-direction: row; }
  &--column { flex-direction: column; }
  &--wrap { flex-wrap: wrap; }
  
  &--gap-none { gap: 0; }
  &--gap-sm { gap: var(--spacing-2); }
  &--gap-md { gap: var(--spacing-4); }
  &--gap-lg { gap: var(--spacing-6); }
  
  &--align-start { align-items: flex-start; }
  &--align-center { align-items: center; }
  &--align-end { align-items: flex-end; }
  &--align-stretch { align-items: stretch; }
  
  &--justify-start { justify-content: flex-start; }
  &--justify-center { justify-content: center; }
  &--justify-end { justify-content: flex-end; }
  &--justify-between { justify-content: space-between; }
  &--justify-around { justify-content: space-around; }
  
  // Stack on mobile
  @media (max-width: $breakpoint-sm) {
    &--row {
      flex-direction: column;
    }
  }
}

// Panel Container
.ui-panel-container {
  background-color: var(--color-white);
  
  &--p-none { padding: 0; }
  &--p-sm { padding: var(--spacing-3); }
  &--p-md { padding: var(--spacing-4); }
  &--p-lg { padding: var(--spacing-6); }
  
  &--bordered { border: 1px solid var(--color-border); }
  &--shadowed { box-shadow: var(--shadow-md); }
  &--rounded { border-radius: var(--radius-md); }
}

// Main Panel Container (with sidebar)
.ui-main-panel-container {
  display: flex;
  min-height: 100%;
  
  &__sidebar {
    flex-shrink: 0;
    width: var(--sidebar-width, 280px);
    background-color: var(--color-gray-100);
    border-right: 1px solid var(--color-border);
  }
  
  &__main {
    flex: 1;
    min-width: 0; // Prevent flex item overflow
  }
  
  &--sidebar-right {
    .ui-main-panel-container__sidebar {
      border-right: none;
      border-left: 1px solid var(--color-border);
    }
  }
  
  @media (max-width: $breakpoint-md) {
    flex-direction: column;
    
    .ui-main-panel-container__sidebar {
      width: 100%;
      border-right: none;
      border-bottom: 1px solid var(--color-border);
    }
  }
}

// Page Body Container
.ui-page-body-container {
  width: 100%;
  padding: var(--spacing-4);
  
  &--centered { margin: 0 auto; }
  
  &--sm { max-width: 576px; }
  &--md { max-width: 768px; }
  &--lg { max-width: 992px; }
  &--xl { max-width: 1200px; }
  &--full { max-width: 100%; }
  
  @media (min-width: $breakpoint-md) {
    padding: var(--spacing-6);
  }
}
```

### Task 7.2: Header Component

```typescript
// src/components/layout/Header/Header.tsx
import React, { useState, ReactNode } from 'react';
import { useResponsive } from '../../../hooks/useResponsive';
import './Header.scss';

interface NavLink {
  label: string;
  href: string;
  active?: boolean;
  disabled?: boolean;
  onClick?: () => void;
}

interface HeaderProps {
  logo?: ReactNode;
  logoHref?: string;
  title?: string;
  navLinks?: NavLink[];
  rightContent?: ReactNode;
  sticky?: boolean;
  variant?: 'light' | 'dark';
  className?: string;
  showHamburger?: boolean | 'auto'; // auto = show on mobile/tablet
  onMenuToggle?: (isOpen: boolean) => void;
}

export const Header: React.FC<HeaderProps> = ({
  logo,
  logoHref = '/',
  title,
  navLinks = [],
  rightContent,
  sticky = false,
  variant = 'light',
  className = '',
  showHamburger = 'auto',
  onMenuToggle
}) => {
  const [isMenuOpen, setIsMenuOpen] = useState(false);
  const { isMobile, isTablet, isDesktop } = useResponsive();
  
  const shouldShowHamburger = 
    showHamburger === true || 
    (showHamburger === 'auto' && (isMobile || isTablet));

  const toggleMenu = () => {
    const newState = !isMenuOpen;
    setIsMenuOpen(newState);
    onMenuToggle?.(newState);
  };

  return (
    <header 
      className={`ui-header ui-header--${variant} ${sticky ? 'ui-header--sticky' : ''} ${className}`.trim()}
    >
      <div className="ui-header__container">
        {/* Logo and Title */}
        <div className="ui-header__brand">
          {logo && (
            <a href={logoHref} className="ui-header__logo">
              {logo}
            </a>
          )}
          {title && (
            <a href={logoHref} className="ui-header__title">
              {title}
            </a>
          )}
        </div>

        {/* Desktop Navigation */}
        {!shouldShowHamburger && navLinks.length > 0 && (
          <nav className="ui-header__nav" aria-label="Main navigation">
            <ul className="ui-header__nav-list">
              {navLinks.map((link, index) => (
                <li key={index} className="ui-header__nav-item">
                  <a
                    href={link.href}
                    className={`ui-header__nav-link ${link.active ? 'ui-header__nav-link--active' : ''} ${link.disabled ? 'ui-header__nav-link--disabled' : ''}`}
                    onClick={link.onClick}
                    aria-current={link.active ? 'page' : undefined}
                  >
                    {link.label}
                  </a>
                </li>
              ))}
            </ul>
          </nav>
        )}

        {/* Right Content */}
        {rightContent && (
          <div className="ui-header__right">{rightContent}</div>
        )}

        {/* Hamburger Menu Button */}
        {shouldShowHamburger && (
          <button
            type="button"
            className={`ui-header__hamburger ${isMenuOpen ? 'ui-header__hamburger--open' : ''}`}
            onClick={toggleMenu}
            aria-expanded={isMenuOpen}
            aria-controls="mobile-menu"
            aria-label="Toggle navigation menu"
          >
            <span className="ui-header__hamburger-line" />
            <span className="ui-header__hamburger-line" />
            <span className="ui-header__hamburger-line" />
          </button>
        )}
      </div>

      {/* Mobile Menu */}
      {shouldShowHamburger && isMenuOpen && (
        <nav 
          id="mobile-menu"
          className="ui-header__mobile-nav"
          aria-label="Mobile navigation"
        >
          <ul className="ui-header__mobile-nav-list">
            {navLinks.map((link, index) => (
              <li key={index} className="ui-header__mobile-nav-item">
                <a
                  href={link.href}
                  className={`ui-header__mobile-nav-link ${link.active ? 'ui-header__mobile-nav-link--active' : ''}`}
                  onClick={(e) => {
                    link.onClick?.();
                    setIsMenuOpen(false);
                  }}
                >
                  {link.label}
                </a>
              </li>
            ))}
          </ul>
        </nav>
      )}
    </header>
  );
};
```

```scss
// src/components/layout/Header/Header.scss
.ui-header {
  width: 100%;
  background-color: var(--color-white);
  border-bottom: 1px solid var(--color-border);
  
  &--sticky {
    position: sticky;
    top: 0;
    z-index: 1000;
  }
  
  &--dark {
    background-color: var(--color-gray-900);
    border-bottom-color: var(--color-gray-800);
    
    .ui-header__title,
    .ui-header__nav-link {
      color: var(--color-white);
    }
  }
  
  &__container {
    display: flex;
    align-items: center;
    justify-content: space-between;
    max-width: 1200px;
    margin: 0 auto;
    padding: var(--spacing-3) var(--spacing-4);
    
    @media (min-width: $breakpoint-md) {
      padding: var(--spacing-4) var(--spacing-6);
    }
  }
  
  &__brand {
    display: flex;
    align-items: center;
    gap: var(--spacing-3);
  }
  
  &__logo {
    display: flex;
    
    img {
      height: 32px;
      width: auto;
      
      @media (min-width: $breakpoint-md) {
        height: 40px;
      }
    }
  }
  
  &__title {
    font-size: var(--font-size-lg);
    font-weight: var(--font-weight-semibold);
    color: var(--color-body-text);
    text-decoration: none;
    
    &:hover {
      color: var(--color-primary);
    }
  }
  
  &__nav {
    display: none;
    
    @media (min-width: $breakpoint-lg) {
      display: block;
    }
  }
  
  &__nav-list {
    display: flex;
    gap: var(--spacing-4);
    list-style: none;
    margin: 0;
    padding: 0;
  }
  
  &__nav-link {
    color: var(--color-gray-700);
    text-decoration: none;
    font-weight: var(--font-weight-medium);
    padding: var(--spacing-2);
    transition: color 0.15s;
    
    &:hover {
      color: var(--color-primary);
    }
    
    &--active {
      color: var(--color-primary);
    }
    
    &--disabled {
      color: var(--color-gray-400);
      pointer-events: none;
    }
  }
  
  &__right {
    display: flex;
    align-items: center;
    gap: var(--spacing-3);
  }
  
  // Hamburger Menu
  &__hamburger {
    display: flex;
    flex-direction: column;
    justify-content: space-between;
    width: 24px;
    height: 18px;
    padding: 0;
    background: none;
    border: none;
    cursor: pointer;
    
    @media (min-width: $breakpoint-lg) {
      display: none;
    }
  }
  
  &__hamburger-line {
    display: block;
    width: 100%;
    height: 2px;
    background-color: var(--color-gray-700);
    transition: transform 0.3s, opacity 0.3s;
  }
  
  &__hamburger--open {
    .ui-header__hamburger-line:nth-child(1) {
      transform: translateY(8px) rotate(45deg);
    }
    .ui-header__hamburger-line:nth-child(2) {
      opacity: 0;
    }
    .ui-header__hamburger-line:nth-child(3) {
      transform: translateY(-8px) rotate(-45deg);
    }
  }
  
  // Mobile Navigation
  &__mobile-nav {
    display: block;
    border-top: 1px solid var(--color-border);
    padding: var(--spacing-4);
    
    @media (min-width: $breakpoint-lg) {
      display: none;
    }
  }
  
  &__mobile-nav-list {
    list-style: none;
    margin: 0;
    padding: 0;
  }
  
  &__mobile-nav-item {
    border-bottom: 1px solid var(--color-gray-200);
    
    &:last-child {
      border-bottom: none;
    }
  }
  
  &__mobile-nav-link {
    display: block;
    padding: var(--spacing-3);
    color: var(--color-gray-700);
    text-decoration: none;
    font-weight: var(--font-weight-medium);
    
    &:hover {
      background-color: var(--color-gray-100);
    }
    
    &--active {
      color: var(--color-primary);
      background-color: var(--color-gray-50);
    }
  }
}
```

### Task 7.3: Footer Component

```typescript
// src/components/layout/Footer/Footer.tsx
import React, { ReactNode } from 'react';
import './Footer.scss';

interface FooterLink {
  label: string;
  href: string;
  external?: boolean;
}

interface FooterColumn {
  title: string;
  links: FooterLink[];
}

interface FooterProps {
  columns?: FooterColumn[];
  copyright?: string;
  logo?: ReactNode;
  socialLinks?: ReactNode;
  bottomContent?: ReactNode;
  variant?: 'light' | 'dark';
  className?: string;
}

export const Footer: React.FC<FooterProps> = ({
  columns = [],
  copyright,
  logo,
  socialLinks,
  bottomContent,
  variant = 'light',
  className = ''
}) => {
  const currentYear = new Date().getFullYear();

  return (
    <footer className={`ui-footer ui-footer--${variant} ${className}`.trim()}>
      <div className="ui-footer__container">
        {/* Top Section - Logo and Columns */}
        {(logo || columns.length > 0) && (
          <div className="ui-footer__top">
            {logo && (
              <div className="ui-footer__brand">{logo}</div>
            )}
            
            {columns.length > 0 && (
              <div className="ui-footer__columns">
                {columns.map((column, index) => (
                  <div key={index} className="ui-footer__column">
                    <h4 className="ui-footer__column-title">{column.title}</h4>
                    <ul className="ui-footer__links">
                      {column.links.map((link, linkIndex) => (
                        <li key={linkIndex}>
                          <a
                            href={link.href}
                            className="ui-footer__link"
                            target={link.external ? '_blank' : undefined}
                            rel={link.external ? 'noopener noreferrer' : undefined}
                          >
                            {link.label}
                            {link.external && <span className="ui-footer__external-icon">↗</span>}
                          </a>
                        </li>
                      ))}
                    </ul>
                  </div>
                ))}
              </div>
            )}
          </div>
        )}

        {/* Bottom Section */}
        <div className="ui-footer__bottom">
          <div className="ui-footer__copyright">
            {copyright || `© ${currentYear} All rights reserved.`}
          </div>
          
          {socialLinks && (
            <div className="ui-footer__social">{socialLinks}</div>
          )}
          
          {bottomContent && (
            <div className="ui-footer__bottom-content">{bottomContent}</div>
          )}
        </div>
      </div>
    </footer>
  );
};
```

```scss
// src/components/layout/Footer/Footer.scss
.ui-footer {
  width: 100%;
  background-color: var(--color-gray-100);
  border-top: 1px solid var(--color-border);
  
  &--dark {
    background-color: var(--color-gray-900);
    border-top-color: var(--color-gray-800);
    color: var(--color-white);
    
    .ui-footer__link {
      color: var(--color-gray-300);
      
      &:hover {
        color: var(--color-white);
      }
    }
    
    .ui-footer__column-title {
      color: var(--color-white);
    }
  }
  
  &__container {
    max-width: 1200px;
    margin: 0 auto;
    padding: var(--spacing-6) var(--spacing-4);
    
    @media (min-width: $breakpoint-md) {
      padding: var(--spacing-8) var(--spacing-6);
    }
  }
  
  &__top {
    display: flex;
    flex-direction: column;
    gap: var(--spacing-6);
    margin-bottom: var(--spacing-6);
    padding-bottom: var(--spacing-6);
    border-bottom: 1px solid var(--color-border);
    
    @media (min-width: $breakpoint-md) {
      flex-direction: row;
      justify-content: space-between;
    }
  }
  
  &__brand {
    flex-shrink: 0;
  }
  
  &__columns {
    display: grid;
    grid-template-columns: repeat(2, 1fr);
    gap: var(--spacing-6);
    
    @media (min-width: $breakpoint-md) {
      grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
    }
  }
  
  &__column-title {
    font-size: var(--font-size-sm);
    font-weight: var(--font-weight-semibold);
    text-transform: uppercase;
    letter-spacing: 0.05em;
    margin: 0 0 var(--spacing-3);
    color: var(--color-gray-700);
  }
  
  &__links {
    list-style: none;
    margin: 0;
    padding: 0;
    
    li {
      margin-bottom: var(--spacing-2);
    }
  }
  
  &__link {
    color: var(--color-gray-600);
    text-decoration: none;
    font-size: var(--font-size-sm);
    transition: color 0.15s;
    
    &:hover {
      color: var(--color-primary);
    }
  }
  
  &__external-icon {
    font-size: 0.75em;
    margin-left: var(--spacing-1);
  }
  
  &__bottom {
    display: flex;
    flex-direction: column;
    align-items: center;
    gap: var(--spacing-4);
    text-align: center;
    
    @media (min-width: $breakpoint-md) {
      flex-direction: row;
      justify-content: space-between;
      text-align: left;
    }
  }
  
  &__copyright {
    font-size: var(--font-size-sm);
    color: var(--color-gray-600);
  }
  
  &__social {
    display: flex;
    gap: var(--spacing-3);
  }
}
```

### Task 7.4: Page Layout Component

```typescript
// src/components/layout/PageLayout/PageLayout.tsx
import React, { ReactNode } from 'react';
import { Header } from '../Header/Header';
import { Footer } from '../Footer/Footer';
import './PageLayout.scss';

interface PageLayoutProps {
  header?: ReactNode;
  footer?: ReactNode;
  children: ReactNode;
  className?: string;
  fullHeight?: boolean;
}

export const PageLayout: React.FC<PageLayoutProps> = ({
  header,
  footer,
  children,
  className = '',
  fullHeight = true
}) => (
  <div className={`ui-page-layout ${fullHeight ? 'ui-page-layout--full-height' : ''} ${className}`.trim()}>
    {header && <div className="ui-page-layout__header">{header}</div>}
    <div className="ui-page-layout__body">{children}</div>
    {footer && <div className="ui-page-layout__footer">{footer}</div>}
  </div>
);

// src/components/layout/PageBody/PageBody.tsx
interface PageBodyProps {
  children: ReactNode;
  className?: string;
}

interface PageBodyTopProps {
  children: ReactNode;
  className?: string;
}

interface PageBodyBottomProps {
  children: ReactNode;
  className?: string;
}

export const PageBody: React.FC<PageBodyProps> & {
  Top: React.FC<PageBodyTopProps>;
  Bottom: React.FC<PageBodyBottomProps>;
} = ({ children, className = '' }) => (
  <div className={`ui-page-body ${className}`.trim()}>{children}</div>
);

PageBody.Top = ({ children, className = '' }) => (
  <div className={`ui-page-body__top ${className}`.trim()}>{children}</div>
);

PageBody.Bottom = ({ children, className = '' }) => (
  <div className={`ui-page-body__bottom ${className}`.trim()}>{children}</div>
);

PageBody.Top.displayName = 'PageBody.Top';
PageBody.Bottom.displayName = 'PageBody.Bottom';
```

```scss
// src/components/layout/PageLayout/PageLayout.scss
.ui-page-layout {
  display: flex;
  flex-direction: column;
  width: 100%;
  
  &--full-height {
    min-height: 100vh;
  }
  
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

.ui-page-body {
  display: flex;
  flex-direction: column;
  flex: 1;
  
  &__top {
    padding: var(--spacing-4) var(--spacing-4) var(--spacing-2);
    border-bottom: 1px solid var(--color-gray-200);
    background-color: var(--color-gray-50);
    
    @media (min-width: $breakpoint-md) {
      padding: var(--spacing-6) var(--spacing-6) var(--spacing-4);
    }
  }
  
  &__bottom {
    flex: 1;
    padding: var(--spacing-4);
    
    @media (min-width: $breakpoint-md) {
      padding: var(--spacing-6);
    }
  }
}
```

## Part 8: Validation Utilities & Formatters

### Task 8.1: Validation Functions

```typescript
// src/utils/validation.ts

export type Validator = (value: any) => string[];

// Basic validators
export const required = (message = 'This field is required'): Validator => 
  (value) => (!value && value !== 0) ? [message] : [];

export const minLength = (min: number, message?: string): Validator =>
  (value) => {
    if (!value) return [];
    const msg = message || `Must be at least ${min} characters`;
    return String(value).length < min ? [msg] : [];
  };

export const maxLength = (max: number, message?: string): Validator =>
  (value) => {
    if (!value) return [];
    const msg = message || `Must be no more than ${max} characters`;
    return String(value).length > max ? [msg] : [];
  };

export const min = (minVal: number, message?: string): Validator =>
  (value) => {
    if (value === '' || value === null || value === undefined) return [];
    const msg = message || `Must be at least ${minVal}`;
    return Number(value) < minVal ? [msg] : [];
  };

export const max = (maxVal: number, message?: string): Validator =>
  (value) => {
    if (value === '' || value === null || value === undefined) return [];
    const msg = message || `Must be no more than ${maxVal}`;
    return Number(value) > maxVal ? [msg] : [];
  };

export const pattern = (regex: RegExp, message = 'Invalid format'): Validator =>
  (value) => {
    if (!value) return [];
    return !regex.test(String(value)) ? [message] : [];
  };

// Email validation
export const email = (message = 'Invalid email address'): Validator =>
  pattern(/^[^\s@]+@[^\s@]+\.[^\s@]+$/, message);

// Phone validation
export const phone = (message = 'Invalid phone number'): Validator =>
  pattern(/^\+?[\d\s()-]{10,}$/, message);

// URL validation
export const url = (message = 'Invalid URL'): Validator =>
  pattern(/^https?:\/\/.+\..+/, message);

// US-specific validators
export const ssn = (message = 'Invalid SSN format'): Validator =>
  (value) => {
    if (!value) return [];
    const digits = String(value).replace(/\D/g, '');
    if (digits.length !== 9) return [message];
    if (/^0{3}|^666|^9/.test(digits)) return [message];
    if (/^.{3}0{2}|^.{5}0{4}/.test(digits)) return [message];
    return [];
  };

export const ein = (message = 'Invalid EIN format'): Validator =>
  (value) => {
    if (!value) return [];
    const digits = String(value).replace(/\D/g, '');
    return digits.length !== 9 ? [message] : [];
  };

export const zipCode = (extended = false, message?: string): Validator =>
  (value) => {
    if (!value) return [];
    const digits = String(value).replace(/\D/g, '');
    const msg = message || `Invalid ZIP code`;
    const validLengths = extended ? [5, 9] : [5];
    return !validLengths.includes(digits.length) ? [msg] : [];
  };

// Date validation
export const dateRange = (minDate?: Date, maxDate?: Date, message?: string): Validator =>
  (value) => {
    if (!value) return [];
    const date = new Date(value);
    if (isNaN(date.getTime())) return ['Invalid date'];
    if (minDate && date < minDate) return [message || `Date must be after ${minDate.toLocaleDateString()}`];
    if (maxDate && date > maxDate) return [message || `Date must be before ${maxDate.toLocaleDateString()}`];
    return [];
  };

export const age = (minAge?: number, maxAge?: number): Validator =>
  (value) => {
    if (!value) return [];
    const errors: string[] = [];
    const dob = new Date(value);
    const today = new Date();
    let calculatedAge = today.getFullYear() - dob.getFullYear();
    const monthDiff = today.getMonth() - dob.getMonth();
    if (monthDiff < 0 || (monthDiff === 0 && today.getDate() < dob.getDate())) {
      calculatedAge--;
    }
    if (minAge !== undefined && calculatedAge < minAge) {
      errors.push(`Must be at least ${minAge} years old`);
    }
    if (maxAge !== undefined && calculatedAge > maxAge) {
      errors.push(`Must be under ${maxAge} years old`);
    }
    return errors;
  };

// Combine validators
export const compose = (...validators: Validator[]): Validator =>
  (value) => validators.flatMap(v => v(value));

// Conditional validation
export const when = (condition: (value: any) => boolean, validator: Validator): Validator =>
  (value) => condition(value) ? validator(value) : [];
```

### Task 8.2: Formatter Functions

```typescript
// src/utils/formatters.ts

// Phone formatter
export const formatPhone = (value: string): string => {
  const digits = value.replace(/\D/g, '').slice(0, 10);
  if (digits.length <= 3) return digits;
  if (digits.length <= 6) return `(${digits.slice(0, 3)}) ${digits.slice(3)}`;
  return `(${digits.slice(0, 3)}) ${digits.slice(3, 6)}-${digits.slice(6)}`;
};

// SSN formatter
export const formatSSN = (value: string, masked = false): string => {
  const digits = value.replace(/\D/g, '').slice(0, 9);
  if (digits.length <= 3) return digits;
  if (digits.length <= 5) return `${digits.slice(0, 3)}-${digits.slice(3)}`;
  const formatted = `${digits.slice(0, 3)}-${digits.slice(3, 5)}-${digits.slice(5)}`;
  if (masked && digits.length === 9) {
    return `***-**-${digits.slice(5)}`;
  }
  return formatted;
};

// EIN formatter
export const formatEIN = (value: string): string => {
  const digits = value.replace(/\D/g, '').slice(0, 9);
  if (digits.length <= 2) return digits;
  return `${digits.slice(0, 2)}-${digits.slice(2)}`;
};

// ZIP code formatter
export const formatZipCode = (value: string, extended = false): string => {
  const digits = value.replace(/\D/g, '').slice(0, extended ? 9 : 5);
  if (!extended || digits.length <= 5) return digits;
  return `${digits.slice(0, 5)}-${digits.slice(5)}`;
};

// Currency formatter
export const formatCurrency = (
  value: number,
  currency = 'USD',
  locale = 'en-US'
): string => {
  return new Intl.NumberFormat(locale, {
    style: 'currency',
    currency
  }).format(value);
};

// Percent formatter
export const formatPercent = (value: number, decimals = 2): string => {
  return `${value.toFixed(decimals)}%`;
};

// Date formatter
export const formatDate = (
  value: Date | string,
  format: 'short' | 'long' | 'iso' = 'short',
  locale = 'en-US'
): string => {
  const date = typeof value === 'string' ? new Date(value) : value;
  
  if (format === 'iso') {
    return date.toISOString().split('T')[0];
  }
  
  return date.toLocaleDateString(locale, {
    year: 'numeric',
    month: format === 'long' ? 'long' : '2-digit',
    day: '2-digit'
  });
};

// Name formatter
export const formatName = (
  value: { firstName?: string; middleName?: string; lastName?: string; prefix?: string; suffix?: string },
  format: 'full' | 'formal' | 'short' = 'full'
): string => {
  const { firstName = '', middleName = '', lastName = '', prefix = '', suffix = '' } = value;
  
  switch (format) {
    case 'formal':
      return [prefix, firstName, middleName, lastName, suffix].filter(Boolean).join(' ');
    case 'short':
      return `${firstName} ${lastName}`.trim();
    default:
      return [firstName, middleName, lastName].filter(Boolean).join(' ');
  }
};
```

---

## Part 9: Library Export & Store Configuration

### Task 9.1: Main Export File

```typescript
// src/index.ts

// Forms
export { Form, useFormContext } from './components/forms/Form/Form';
export { Input } from './components/forms/Input/Input';
export { Select } from './components/forms/Select/Select';
export { Button } from './components/forms/Button/Button';
export { Fieldset } from './components/forms/Fieldset/Fieldset';
export { Legend } from './components/forms/Legend/Legend';
export { Checkbox } from './components/forms/Checkbox/Checkbox';
export { RadioGroup, Radio } from './components/forms/RadioGroup/RadioGroup';
export { Option } from './components/forms/Option/Option';
export { Optgroup } from './components/forms/Optgroup/Optgroup';
export { Datalist } from './components/forms/Datalist/Datalist';
export { Output } from './components/forms/Output/Output';

// Specialized Inputs
export { SSNInput } from './components/forms/SSNInput/SSNInput';
export { EINInput } from './components/forms/EINInput/EINInput';
export { DOBInput } from './components/forms/DOBInput/DOBInput';
export { ZipCodeInput } from './components/forms/ZipCodeInput/ZipCodeInput';
export { PercentInput } from './components/forms/PercentInput/PercentInput';
export { AddressInput } from './components/forms/AddressInput/AddressInput';
export { NameInput } from './components/forms/NameInput/NameInput';

// Display Components
export { Card } from './components/display/Card/Card';
export { Heading } from './components/display/Heading/Heading';
export { MarkupRenderer } from './components/display/MarkupRenderer/MarkupRenderer';

// Feedback Components
export { Alert } from './components/feedback/Alert/Alert';
export { Modal } from './components/feedback/Modal/Modal';
export { Toast } from './components/feedback/Toast/Toast';
export { HelpPopup } from './components/feedback/HelpPopup/HelpPopup';

// Navigation Components
export { Tabs } from './components/navigation/Tabs/Tabs';

// Layout Components
export { Header } from './components/layout/Header/Header';
export { Footer } from './components/layout/Footer/Footer';
export { PageLayout } from './components/layout/PageLayout/PageLayout';
export { PageBody } from './components/layout/PageBody/PageBody';
export { 
  ElemContainer,
  SectionContainer,
  GroupContainer,
  PanelContainer,
  MainPanelContainer,
  PageBodyContainer
} from './components/layout/containers';

// Hooks
export { useField } from './hooks/useField';
export { useForm } from './hooks/useForm';
export { useResponsive } from './hooks/useResponsive';

// Store
export { default as uiFieldsReducer } from './store/slices/uiFieldsSlice';
export * from './store/slices/uiFieldsSlice';
export * from './store/selectors/fieldSelectors';

// Utilities
export * from './utils/validation';
export * from './utils/formatters';

// Types
export * from './types/field.types';
export * from './types/form.types';
export * from './types/layout.types';

// Theme
import './theme/index.scss';
```

### Task 9.2: Store Configuration for Consuming Apps

```typescript
// Store integration example for consuming applications
// src/store/example-store-config.ts

import { configureStore } from '@reduxjs/toolkit';
import { uiFieldsReducer } from 'ui-lib';

// Consumer app's store configuration
export const store = configureStore({
  reducer: {
    ui: {
      fields: uiFieldsReducer
    },
    // ... other app reducers
  }
});

export type RootState = ReturnType<typeof store.getState>;
export type AppDispatch = typeof store.dispatch;
```

---

## Part 10: Usage Examples

### Example 1: Basic Form

```tsx
import React from 'react';
import { Provider } from 'react-redux';
import { store } from './store';
import {
  Form,
  Input,
  Select,
  Option,
  Button,
  Fieldset,
  Legend,
  RadioGroup,
  Radio,
  Checkbox,
  required,
  email,
  compose
} from 'ui-lib';

const ContactForm = () => {
  const handleSubmit = (values: Record<string, any>) => {
    console.log('Form submitted:', values);
  };

  const validateForm = (values: Record<string, any>) => ({
    email: compose(required(), email())(values.email),
    firstName: required('First name is required')(values.firstName),
    lastName: required('Last name is required')(values.lastName),
  });

  return (
    <Provider store={store}>
      <Form 
        formId="contact-form"
        onSubmit={handleSubmit}
        validate={validateForm}
      >
        <Fieldset>
          <Legend>Personal Information</Legend>
          
          <Input
            fieldId="firstName"
            label="First Name"
            required
          />
          
          <Input
            fieldId="lastName"
            label="Last Name"
            required
          />
          
          <Input
            fieldId="email"
            type="email"
            label="Email Address"
            required
            helpText="We'll never share your email."
          />
        </Fieldset>

        <Fieldset>
          <Legend>Preferences</Legend>
          
          <Select 
            fieldId="country" 
            label="Country" 
            placeholder="Select a country"
          >
            <Option value="us">United States</Option>
            <Option value="ca">Canada</Option>
            <Option value="uk">United Kingdom</Option>
          </Select>

          <RadioGroup fieldId="contactMethod" label="Preferred Contact Method">
            <Radio value="email" label="Email" />
            <Radio value="phone" label="Phone" />
            <Radio value="mail" label="Mail" />
          </RadioGroup>

          <Checkbox 
            fieldId="newsletter" 
            label="Subscribe to newsletter" 
          />
        </Fieldset>

        <Button type="submit" variant="primary">
          Submit
        </Button>
      </Form>
    </Provider>
  );
};
```

### Example 2: Page Layout

```tsx
import React from 'react';
import {
  PageLayout,
  Header,
  Footer,
  PageBody,
  PageBodyContainer,
  MainPanelContainer,
  Card,
  Heading
} from 'ui-lib';

const DashboardPage = () => {
  const navLinks = [
    { label: 'Dashboard', href: '/dashboard', active: true },
    { label: 'Settings', href: '/settings' },
    { label: 'Help', href: '/help' }
  ];

  const footerColumns = [
    {
      title: 'Company',
      links: [
        { label: 'About', href: '/about' },
        { label: 'Careers', href: '/careers' }
      ]
    },
    {
      title: 'Support',
      links: [
        { label: 'Help Center', href: '/help' },
        { label: 'Contact', href: '/contact' }
      ]
    }
  ];

  const sidebar = (
    <nav>
      <ul>
        <li><a href="/overview">Overview</a></li>
        <li><a href="/analytics">Analytics</a></li>
        <li><a href="/reports">Reports</a></li>
      </ul>
    </nav>
  );

  return (
    <PageLayout
      header={
        <Header
          logo={<img src="/logo.svg" alt="Logo" />}
          title="My App"
          navLinks={navLinks}
          showHamburger="auto"
        />
      }
      footer={
        <Footer 
          columns={footerColumns}
          copyright="© 2024 My Company"
        />
      }
    >
      <PageBody>
        <PageBody.Top>
          <Heading level={1}>Dashboard</Heading>
          <p>Welcome back! Here's your overview.</p>
        </PageBody.Top>
        
        <PageBody.Bottom>
          <MainPanelContainer sidebar={sidebar} collapseSidebarOnMobile>
            <PageBodyContainer maxWidth="xl">
              <Card>
                <Card.Header>
                  <Card.Title>Recent Activity</Card.Title>
                </Card.Header>
                <Card.Body>
                  <p>Your recent activity will appear here.</p>
                </Card.Body>
              </Card>
            </PageBodyContainer>
          </MainPanelContainer>
        </PageBody.Bottom>
      </PageBody>
    </PageLayout>
  );
};
```

### Example 3: Specialized Inputs

```tsx
import React from 'react';
import {
  Form,
  SSNInput,
  EINInput,
  DOBInput,
  ZipCodeInput,
  PercentInput,
  AddressInput,
  NameInput,
  Button
} from 'ui-lib';

const TaxForm = () => {
  const handleSubmit = (values: Record<string, any>) => {
    console.log('Tax form values:', values);
  };

  return (
    <Form formId="tax-form" onSubmit={handleSubmit}>
      <NameInput 
        fieldId="fullName"
        label="Legal Name"
        showPrefix
        showMiddle
        showSuffix
        required
      />
      
      <SSNInput 
        fieldId="ssn"
        masked
        required
      />
      
      <EINInput 
        fieldId="ein"
        label="Employer ID (if applicable)"
      />
      
      <DOBInput 
        fieldId="dob"
        minAge={18}
        required
      />
      
      <AddressInput 
        fieldId="address"
        label="Mailing Address"
        showStreet2
        required
      />
      
      <ZipCodeInput 
        fieldId="workZip"
        label="Work Location ZIP"
        extended
      />
      
      <PercentInput 
        fieldId="ownershipPercent"
        label="Ownership Percentage"
        min={0}
        max={100}
        decimals={2}
      />
      
      <Button type="submit" variant="primary">
        Continue
      </Button>
    </Form>
  );
};
```

### Example 4: Modal & Toast

```tsx
import React, { useState } from 'react';
import { Modal, Toast, Button, Alert } from 'ui-lib';

const FeedbackExample = () => {
  const [showModal, setShowModal] = useState(false);
  const [showToast, setShowToast] = useState(false);

  return (
    <>
      <Alert variant="info" dismissible>
        <Alert.Heading>Note</Alert.Heading>
        Click the buttons below to see feedback components in action.
      </Alert>

      <Button onClick={() => setShowModal(true)}>Open Modal</Button>
      <Button onClick={() => setShowToast(true)} variant="secondary">Show Toast</Button>

      <Modal show={showModal} onHide={() => setShowModal(false)} centered>
        <Modal.Header closeButton>
          <Modal.Title>Confirmation</Modal.Title>
        </Modal.Header>
        <Modal.Body>
          Are you sure you want to proceed with this action?
        </Modal.Body>
        <Modal.Footer>
          <Button variant="secondary" onClick={() => setShowModal(false)}>
            Cancel
          </Button>
          <Button variant="primary" onClick={() => setShowModal(false)}>
            Confirm
          </Button>
        </Modal.Footer>
      </Modal>

      <Toast.Container position="top-end">
        <Toast 
          show={showToast} 
          onClose={() => setShowToast(false)}
          autohide
          delay={5000}
          variant="success"
        >
          <Toast.Header>Success</Toast.Header>
          <Toast.Body>Your changes have been saved successfully!</Toast.Body>
        </Toast>
      </Toast.Container>
    </>
  );
};
```

---

## Testing Guidelines

### Task: Create Component Tests

```typescript
// Example test file: src/components/forms/Input/Input.test.tsx
import React from 'react';
import { render, screen, fireEvent } from '@testing-library/react';
import { Provider } from 'react-redux';
import { configureStore } from '@reduxjs/toolkit';
import { Form } from '../Form/Form';
import { Input } from './Input';
import uiFieldsReducer from '../../../store/slices/uiFieldsSlice';

const createTestStore = () => configureStore({
  reducer: {
    ui: { fields: uiFieldsReducer }
  }
});

const renderWithProvider = (component: React.ReactElement) => {
  const store = createTestStore();
  return render(
    <Provider store={store}>
      <Form formId="test-form">{component}</Form>
    </Provider>
  );
};

describe('Input Component', () => {
  it('renders with label', () => {
    renderWithProvider(<Input fieldId="test" label="Test Label" />);
    expect(screen.getByLabelText('Test Label')).toBeInTheDocument();
  });

  it('shows required indicator', () => {
    renderWithProvider(<Input fieldId="test" label="Test" required />);
    expect(screen.getByText('*')).toBeInTheDocument();
  });

  it('handles value changes', () => {
    renderWithProvider(<Input fieldId="test" label="Test" />);
    const input = screen.getByLabelText('Test');
    fireEvent.change(input, { target: { value: 'Hello' } });
    expect(input).toHaveValue('Hello');
  });

  it('shows validation errors on blur', () => {
    const validate = (v: string) => v ? [] : ['Required'];
    renderWithProvider(<Input fieldId="test" label="Test" validate={validate} />);
    const input = screen.getByLabelText('Test');
    fireEvent.blur(input);
    expect(screen.getByRole('alert')).toHaveTextContent('Required');
  });

  it('displays help text', () => {
    renderWithProvider(<Input fieldId="test" label="Test" helpText="Help message" />);
    expect(screen.getByText('Help message')).toBeInTheDocument();
  });
});
```

---

## Summary

This AI prompt provides a complete specification for building a React UI component library with:

1. **Theme System**: CSS custom properties for colors, typography, spacing, and breakpoints
2. **Redux State Management**: Centralized form state with CRUD operations
3. **Form Components**: Input, Select, Button, Fieldset, Legend, Checkbox, RadioGroup
4. **Specialized Inputs**: SSN, EIN, DOB, ZipCode, Percent, Address, Name
5. **Display Components**: Card, Heading, MarkupRenderer
6. **Feedback Components**: Alert, Modal, Toast, HelpPopup
7. **Navigation**: Tabs
8. **Layout Components**: Header, Footer, PageLayout, responsive containers
9. **Validation & Formatting Utilities**: Composable validators and formatters
10. **Mobile-first Responsive Design**: useResponsive hook, hamburger menu, collapsible containers

The library is designed for:
- Educational purposes (understanding UI implementation)
- Full control over styling and behavior
- Internal bug fixes without external dependencies
- React + Redux + TypeScript + SCSS stack
