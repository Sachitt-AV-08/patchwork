# patchwork

One CLI to set, get, and diff config files across YAML, JSON, TOML, and .env formats.

## Install

```bash
pip install .
pip install ".[yaml,toml]"  # with YAML + TOML support
```

## Usage

```bash
# Set a value (auto-creates nested keys)
patchwork config.yaml set server.port 8080
patchwork .env set DATABASE_URL "postgresql://localhost/mydb"

# Get a value
patchwork config.yaml get server.port
patchwork pyproject.toml get project.version

# Delete a key
patchwork config.yaml delete server.debug

# Diff two config files
patchwork config.yaml diff config.production.yaml

# List all keys
patchwork config.json list
```

## Supported Formats

| Format | Extension | Auto-detected |
|--------|-----------|---------------|
| JSON | `.json` | Yes |
| YAML | `.yaml`, `.yml` | Yes |
| TOML | `.toml` | Yes |
| Env | `.env` | Yes |

## Author

A.V. Sachitt — [GitHub](https://github.com/Sachitt-AV-08)
