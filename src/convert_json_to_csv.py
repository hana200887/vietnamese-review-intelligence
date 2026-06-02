import argparse
import json
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parents[1]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
SUPPORTED_EXTENSIONS = {".json", ".jsonl"}


def resolve_path(path_str: str) -> Path:
    path = Path(path_str)
    if path.is_absolute():
        return path
    return PROJECT_ROOT / path


def load_json_file(path: Path):
    try:
        with path.open("r", encoding="utf-8") as file:
            return json.load(file)
    except json.JSONDecodeError:
        rows = []
        with path.open("r", encoding="utf-8") as file:
            for line_number, line in enumerate(file, start=1):
                line = line.strip()
                if not line:
                    continue
                try:
                    rows.append(json.loads(line))
                except json.JSONDecodeError as exc:
                    raise ValueError(
                        f"Invalid JSON at line {line_number} in {path}"
                    ) from exc
        return rows


def normalize_records(data, source_path: Path):
    if isinstance(data, list):
        return data

    if isinstance(data, dict):
        for key, value in data.items():
            if isinstance(value, list):
                print(f"Using list field '{key}' from {source_path.name}")
                return value
        return [data]

    raise TypeError(f"Unsupported JSON structure in {source_path}")


def convert_file(input_path: Path, output_path: Path):
    data = load_json_file(input_path)
    records = normalize_records(data, input_path)
    df = pd.json_normalize(records)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False, encoding="utf-8-sig")

    print(f"Converted {input_path.name} -> {output_path}")
    print(f"Rows: {df.shape[0]}, Columns: {df.shape[1]}")
    print(f"Columns: {df.columns.tolist()}")


def find_input_files():
    if not RAW_DIR.exists():
        raise FileNotFoundError(f"Input directory not found: {RAW_DIR}")

    input_files = sorted(
        path
        for path in RAW_DIR.iterdir()
        if path.is_file() and path.suffix.lower() in SUPPORTED_EXTENSIONS
    )

    if not input_files:
        raise FileNotFoundError(
            f"No .json or .jsonl files found in {RAW_DIR}"
        )

    return input_files


def parse_args():
    parser = argparse.ArgumentParser(
        description="Convert JSON or JSONL files to CSV."
    )
    parser.add_argument(
        "--input",
        help="Relative or absolute path to one JSON/JSONL file. If omitted, all files in data/raw are converted.",
    )
    parser.add_argument(
        "--output",
        help="Relative or absolute CSV output path. Only used together with --input.",
    )
    return parser.parse_args()


def main():
    args = parse_args()

    if args.output and not args.input:
        raise ValueError("--output requires --input")

    if args.input:
        input_path = resolve_path(args.input)
        if not input_path.exists():
            raise FileNotFoundError(f"Input file not found: {input_path}")
        output_path = (
            resolve_path(args.output)
            if args.output
            else PROCESSED_DIR / f"{input_path.stem}.csv"
        )
        convert_file(input_path, output_path)
        return

    for input_path in find_input_files():
        output_path = PROCESSED_DIR / f"{input_path.stem}.csv"
        convert_file(input_path, output_path)


if __name__ == "__main__":
    main()
