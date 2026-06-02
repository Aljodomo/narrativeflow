import argparse
import csv
import sys
from pathlib import Path
from extract_units.extract_units_workflow import extract_text_units_langgraph
from extract_units.models import TextUnit


def main():
    parser = argparse.ArgumentParser(
        description="Extract text units from a text file and save to CSV."
    )
    parser.add_argument("input_path", type=str, help="Path to the input text file")
    parser.add_argument(
        "output_path",
        type=str,
        help="Path for the output CSV file which will be created as /output/{input_name}.csv if only directory provided",
    )
    args = parser.parse_args()

    input_path = Path(args.input_path)
    output_path = Path(args.output_path)
    # check if output is a directory
    if output_path.is_dir():
        output_path = output_path / f"{input_path.stem}.csv"

    if not input_path.exists():
        print(f"Error: Input file '{input_path}' does not exist.")
        sys.exit(1)

    print(f"Reading from {input_path}...")
    with open(input_path, "r", encoding="utf-8") as f:
        speech = f.read().strip()

    result = extract_text_units_langgraph(speech)

    print(f"Writing {len(result.units)} units to {output_path}...")

    output_path.parent.mkdir(parents=True, exist_ok=True)

    with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = list(TextUnit.model_fields.keys())
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for unit in result.units:
            writer.writerow(unit.model_dump())

    print("Done!")


if __name__ == "__main__":
    main()
