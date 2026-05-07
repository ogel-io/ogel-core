# ogel-core

Organized Generic Exchange Loader - Core transformation engine.

A configurable CLI tool for converting messy CSV data into structured DuckDB databases with YAML-based mappings and validation rules.

## Installation

```bash
pip install ogel-core
```

## Quick Start

```bash
# Load CSV data to DuckDB using a config
ogel load --config my_config.yaml --input data.csv --db output.duckdb

# Validate input without loading
ogel validate --config config.yaml --input data.csv

# Initialize empty DuckDB with schema from config
ogel init-db --config config.yaml --db output.duckdb
```

## Configuration

Configs define source-to-target column mappings, type conversions, and validation rules:

```yaml
name: "simple_mapper"
version: "1.0.0"

source:
  delimiter: ";"
  encoding: "utf-8"
  skip_rows: 0

mappings:
  - source_col: "DATE"
    target_col: "transaction_date"
    type: "date"
    format: "%Y%m%d"
  - source_col: "AMT"
    target_col: "amount"
    type: "float"

validations:
  - target_col: "amount"
    rules:
      - type: "not_null"
      - type: "positive"
```

## Extending Configs

Specialized configs can extend generic ones by setting `extends` to a path relative to the configs directory:

```yaml
extends: "simple_column_mapper.yaml"

mappings:
  - source_col: "TXN_DATE"
    target_col: "transaction_date"
    type: "date"
    format: "%d.%m.%Y"
```

## Development

```bash
pip install -e "ogel-core[dev]"
pytest
```