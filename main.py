import argparse
import json
from pathlib import Path


def reject_constant(value):
    raise ValueError(f"nonstandard JSON constant: {value}")


def validate_lines(lines, required=()):
    """Yield one validation result per physical line without retaining the input."""
    for number, line in enumerate(lines, 1):
        error = None
        try:
            value = json.loads(line, parse_constant=reject_constant)
            if required:
                if not isinstance(value, dict):
                    raise ValueError("required fields need a JSON object")
                missing = [field for field in required if field not in value]
                if missing:
                    raise ValueError("missing fields: " + ", ".join(missing))
        except ValueError as exc:
            error = str(exc)
        yield {"line": number, "valid": error is None, "error": error}


def main():
    parser = argparse.ArgumentParser(description="Validate UTF-8 JSON Lines; exit 1 for invalid records, 2 for read errors.")
    parser.add_argument("path", type=Path)
    parser.add_argument("--required", action="append", default=[])
    args = parser.parse_args()
    count = invalid = 0
    try:
        with args.path.open(encoding="utf-8") as handle:
            for result in validate_lines(handle, args.required):
                count += 1
                if not result["valid"]:
                    invalid += 1
                    print(json.dumps(result, ensure_ascii=False))
    except (OSError, UnicodeError) as error:
        parser.exit(2, f"error: {error}\n")
    print(json.dumps({"records": count, "valid": count - invalid, "invalid": invalid}))
    raise SystemExit(1 if invalid else 0)


if __name__ == "__main__":
    main()
