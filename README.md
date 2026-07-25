# patchwork

![Python 3.10+](https://img.shields.io/badge/python-3.10%2B-blue)
![License MIT](https://img.shields.io/badge/license-MIT-green)
![COSMIC Ecosystem](https://img.shields.io/badge/ecosystem-COSMIC-purple)

One CLI to set, get, diff, and list config values across YAML, JSON, TOML, and `.env` files — with dot-notation for nested keys.

## Features

- Read and write nested config with dot-notation (`server.port`, `database.pool.max_size`)
- Auto-detects format from file extension — no flags needed
- Diff two config files with a unified key-by-key comparison
- List all flattened keys in any config file
- Auto-converts types (booleans, ints, floats) on set
- Creates files and nested keys on first write

## Quick Start

```bash
pip install ".[yaml,toml]"
patchwork config.yaml set server.port 8080
patchwork config.yaml get server.port
```

## Install

```bash
pip install git+https://github.com/Sachitt-AV-08/patchwork.git
```

Or from source with optional format support:

```bash
git clone https://github.com/Sachitt-AV-08/patchwork.git
cd patchwork
pip install .              # JSON + .env only (stdlib)
pip install ".[yaml,toml]" # with YAML + TOML support
```

### Dependencies

| Format | Required | Package |
|--------|----------|---------|
| JSON | No (stdlib) | — |
| .env | No (stdlib) | — |
| YAML | Optional | `pyyaml` |
| TOML | Optional | `tomli` (Python <3.11), `tomli-w` |

## Usage

```bash
# Set a value (auto-creates nested keys and file if missing)
patchwork config.yaml set server.port 8080
patchwork .env set DATABASE_URL "postgresql://localhost/mydb"

# Get a value (dot-notation for nested access)
patchwork config.yaml get server.port
patchwork pyproject.toml get project.version

# Delete a key
patchwork config.yaml delete server.debug

# Diff two config files
patchwork config.yaml diff config.production.yaml

# List all keys (flattened dot-notation)
patchwork config.json list
```

### Auto-created files

`set` creates the file if it doesn't exist:

```bash
patchwork new_config.yaml set app.name "my-service"
# Creates new_config.yaml with: app: { name: my-service }
```

### Type coercion

Values are automatically converted:

```bash
patchwork config.yaml set server.port 8080       # int
patchwork config.yaml set app.debug true          # bool
patchwork config.yaml set app.ratio 3.14          # float
patchwork config.yaml set app.name "my-service"   # string
```

## Supported Formats

| Format | Extensions | Read | Write | Auto-detected |
|--------|-----------|------|-------|---------------|
| JSON | `.json` | Yes | Yes | Yes |
| YAML | `.yaml`, `.yml` | Yes | Yes | Yes |
| TOML | `.toml` | Yes | Yes | Yes |
| Env | `.env` | Yes | Yes | Yes |

## Architecture

```
patchwork/
├── cli.py              # Entry point — argparse CLI with subcommands
│   ├── detect_format()    # Maps file extension to format handler
│   ├── load_file()        # Reads any supported format into dict
│   ├── save_file()        # Writes dict back to any supported format
│   ├── dot_get()          # Nested key retrieval via dot-notation
│   ├── dot_set()          # Nested key creation with auto-type coercion
│   ├── dot_delete()       # Nested key removal
│   └── diff_dicts()       # Recursive dict diff with +/-/~ markers
└── __init__.py         # Package metadata (v1.0.0)
```

### Diff Output Format

```
Differences between config.yaml and config.production.yaml:
  + database.replica_host = "replica.prod.internal"
  - server.debug = true → false
  ~ server.port: 3000 → 8080
```

| Marker | Meaning |
|--------|---------|
| `+` | Key exists only in the second file |
| `-` | Key exists only in the first file |
| `~` | Key exists in both but with different values |

## License

MIT — see [LICENSE](LICENSE) for details.

---

**Author:** A.V. Sachitt — [GitHub](https://github.com/Sachitt-AV-08)
