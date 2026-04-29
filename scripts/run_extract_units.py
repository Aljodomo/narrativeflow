import argparse
import csv
import sys
from pathlib import Path
from extract_units.extract_units import extract_text_units


def main():
    parser = argparse.ArgumentParser(
        description="Extract text units from a text file and save to CSV."
    )
    parser.add_argument("input_path", type=str, help="Path to the input text file")
    parser.add_argument("output_path", type=str, help="Path for the output CSV file")
    parser.add_argument("--pro", action="store_true", help="Use the DeepSeek Pro model")
    parser.add_argument(
        "--re",
        "--reasoning-effort",
        type=str,
        choices=["low", "medium", "high", "max"],
        default="low",
        help="Reasoning effort level",
    )
    args = parser.parse_args()

    input_path = Path(args.input_path)
    output_path = Path(args.output_path)

    if not input_path.exists():
        print(f"Error: Input file '{input_path}' does not exist.")
        sys.exit(1)

    print(f"Reading from {input_path}...")
    with open(input_path, "r", encoding="utf-8") as f:
        speech = f.read().strip()

    model_choice = "DeepSeek Pro" if args.pro else "DeepSeek Flash"
    print(f"Using Model: {model_choice} | Reasoning Effort: {args.re}")
    result = extract_text_units(speech, use_pro=args.pro, reasoning_effort=args.re)

    print(f"Writing {len(result.units)} units to {output_path}...")
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w", newline="", encoding="utf-8") as csvfile:
        fieldnames = ["id", "text", "subject", "sentiment"]
        writer = csv.DictWriter(csvfile, fieldnames=fieldnames)

        writer.writeheader()
        for unit in result.units:
            writer.writerow(
                {
                    "id": unit.id,
                    "text": unit.text,
                    "subject": unit.subject,
                    "sentiment": unit.sentiment,
                }
            )

    print("Done!")


if __name__ == "__main__":
    main()
