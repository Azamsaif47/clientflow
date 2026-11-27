# jsonl-check-kit

A streaming JSON Lines validator with required-field checks and readable diagnostics.

## Usage

Requires Python 3.9+; no third-party packages.

```sh
python3 main.py examples/sample.jsonl --required id --required text
```

Blank lines are invalid. Required fields are top-level keys; null values count as present. Nonstandard NaN and Infinity constants are rejected. Duplicate object keys follow Python JSON semantics (last value wins). The validator streams lines, but each line must fit in memory.

## Tests

```sh
python3 -m unittest discover -v
```

## History disclosure

This project was created on November 27, 2026. Its earlier calendar commits are synthetic and backdated for a contribution-calendar experiment; they do not represent development performed on those dates. Actual project implementation is committed with its creation date.
