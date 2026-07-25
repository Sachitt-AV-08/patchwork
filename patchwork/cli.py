#!/usr/bin/env python3
"""patchwork — One CLI to set/get/diff config files across YAML, JSON, TOML."""

import argparse
import json
import sys
from pathlib import Path


def detect_format(path: Path) -> str:
    ext = path.suffix.lower()
    if ext == ".json":
        return "json"
    elif ext in (".yaml", ".yml"):
        return "yaml"
    elif ext == ".toml":
        return "toml"
    elif ext == ".env":
        return "env"
    return "json"


def load_file(path: Path) -> dict:
    fmt = detect_format(path)
    content = path.read_text(encoding="utf-8")

    if fmt == "json":
        return json.loads(content)
    elif fmt == "yaml":
        try:
            import yaml
            return yaml.safe_load(content) or {}
        except ImportError:
            print("Error: PyYAML not installed. Run: pip install pyyaml", file=sys.stderr)
            sys.exit(1)
    elif fmt == "toml":
        try:
            import tomllib
            return tomllib.loads(content)
        except ImportError:
            try:
                import tomli
                return tomli.loads(content)
            except ImportError:
                print("Error: tomli not installed. Run: pip install tomli", file=sys.stderr)
                sys.exit(1)
    elif fmt == "env":
        result = {}
        for line in content.splitlines():
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "=" in line:
                k, _, v = line.partition("=")
                result[k.strip()] = v.strip().strip("\"'")
        return result
    return {}


def save_file(path: Path, data: dict):
    fmt = detect_format(path)
    if fmt == "json":
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    elif fmt == "yaml":
        try:
            import yaml
            path.write_text(yaml.dump(data, default_flow_style=False, allow_unicode=True), encoding="utf-8")
        except ImportError:
            print("Error: PyYAML not installed", file=sys.stderr)
            sys.exit(1)
    elif fmt == "toml":
        try:
            import tomli_w
            path.write_text(tomli_w.dumps(data), encoding="utf-8")
        except ImportError:
            # Fallback: manual TOML-ish output
            lines = []
            for k, v in data.items():
                if isinstance(v, str):
                    lines.append(f'{k} = "{v}"')
                elif isinstance(v, bool):
                    lines.append(f"{k} = {'true' if v else 'false'}")
                elif isinstance(v, (int, float)):
                    lines.append(f"{k} = {v}")
            path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    elif fmt == "env":
        lines = [f"{k}={v}" for k, v in data.items()]
        path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def dot_get(data: dict, key: str):
    """Get a nested key like 'server.port'."""
    parts = key.split(".")
    current = data
    for part in parts:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return None
    return current


def dot_set(data: dict, key: str, value: str) -> dict:
    """Set a nested key like 'server.port'."""
    parts = key.split(".")
    current = data
    for part in parts[:-1]:
        if part not in current or not isinstance(current[part], dict):
            current[part] = {}
        current = current[part]

    # Auto-convert types
    if value.lower() == "true":
        current[parts[-1]] = True
    elif value.lower() == "false":
        current[parts[-1]] = False
    else:
        try:
            current[parts[-1]] = int(value)
        except ValueError:
            try:
                current[parts[-1]] = float(value)
            except ValueError:
                current[parts[-1]] = value
    return data


def dot_delete(data: dict, key: str) -> dict:
    """Delete a nested key."""
    parts = key.split(".")
    current = data
    for part in parts[:-1]:
        if isinstance(current, dict) and part in current:
            current = current[part]
        else:
            return data
    current.pop(parts[-1], None)
    return data


def diff_dicts(a: dict, b: dict, prefix: str = "") -> list[str]:
    """Diff two dicts, return list of differences."""
    diffs = []
    all_keys = set(list(a.keys()) + list(b.keys()))
    for k in sorted(all_keys):
        full_key = f"{prefix}.{k}" if prefix else k
        if k not in a:
            diffs.append(f"+ {full_key} = {json.dumps(b[k])}")
        elif k not in b:
            diffs.append(f"- {full_key} = {json.dumps(a[k])}")
        elif isinstance(a[k], dict) and isinstance(b[k], dict):
            diffs.extend(diff_dicts(a[k], b[k], full_key))
        elif a[k] != b[k]:
            diffs.append(f"~ {full_key}: {json.dumps(a[k])} → {json.dumps(b[k])}")
    return diffs


def main():
    parser = argparse.ArgumentParser(
        prog="patchwork",
        description="Config file patcher — set/get/diff across YAML, JSON, TOML",
    )
    parser.add_argument("file", help="Config file path")
    sub = parser.add_subparsers(dest="command")

    set_p = sub.add_parser("set", help="Set a value")
    set_p.add_argument("key", help="Dot-notation key (e.g. server.port)")
    set_p.add_argument("value", help="Value to set")

    get_p = sub.add_parser("get", help="Get a value")
    get_p.add_argument("key", help="Dot-notation key")

    del_p = sub.add_parser("delete", help="Delete a key")
    del_p.add_argument("key", help="Dot-notation key")

    diff_p = sub.add_parser("diff", help="Diff with another file")
    diff_p.add_argument("other", help="Other config file to compare")

    sub.add_parser("list", help="List all keys")

    args = parser.parse_args()
    path = Path(args.file)

    if not path.exists() and args.command != "set":
        print(f"Error: {path} does not exist", file=sys.stderr)
        sys.exit(1)

    if args.command == "set":
        data = load_file(path) if path.exists() else {}
        data = dot_set(data, args.key, args.value)
        save_file(path, data)
        print(f"Set {args.key} = {args.value}")

    elif args.command == "get":
        data = load_file(path)
        value = dot_get(data, args.key)
        if value is None:
            print(f"Key '{args.key}' not found", file=sys.stderr)
            sys.exit(1)
        if isinstance(value, (dict, list)):
            print(json.dumps(value, indent=2))
        else:
            print(value)

    elif args.command == "delete":
        data = load_file(path)
        data = dot_delete(data, args.key)
        save_file(path, data)
        print(f"Deleted {args.key}")

    elif args.command == "diff":
        other = load_file(Path(args.other))
        current = load_file(path)
        diffs = diff_dicts(current, other)
        if diffs:
            print(f"Differences between {args.file} and {args.other}:")
            for d in diffs:
                print(f"  {d}")
        else:
            print("Files are identical.")

    elif args.command == "list":
        data = load_file(path)

        def _list(d, prefix=""):
            for k, v in d.items():
                full = f"{prefix}.{k}" if prefix else k
                if isinstance(v, dict):
                    _list(v, full)
                else:
                    print(f"  {full} = {json.dumps(v)}")

        _list(data)

    else:
        parser.print_help()


if __name__ == "__main__":
    main()
