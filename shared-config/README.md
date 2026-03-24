# Shared Configuration

Shared configuration package for AI Debugger workspace.

## Installation

```bash
pip install -e .
```

## Usage

### From Environment Variables

```python
from shared_config import get_settings

settings = get_settings()
print(settings.LLM_PROVIDER)  # "lm_studio"
print(settings.get_ws_url())  # "ws://localhost:8080"
```

### From YAML File

```python
from shared_config import get_config

config = get_config("config.yaml")
llm_model = config.get("llm.model", "default-model")
```

### Provider Configs

```python
from shared_config import get_settings, LLMProviderConfig

settings = get_settings()
llm_config = LLMProviderConfig.from_settings(settings)
```

## Configuration Priority

1. Runtime overrides (highest)
2. Environment variables
3. YAML config file
4. Default values (lowest)

## Testing

```bash
pytest tests/ -v
```

config = get_config()
print(config.llm_provider)

````

## Testing

```bash
pytest
````
