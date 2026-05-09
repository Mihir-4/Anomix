from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from app.services.generator.synthetic import SyntheticTransactionFactory
from ml.training_config import DATA_DIR, DEFAULT_DATASET_PATH


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate synthetic fraud training data.")
    parser.add_argument("--rows", type=int, default=10000, help="Number of synthetic rows to generate.")
    parser.add_argument(
        "--output",
        type=Path,
        default=DEFAULT_DATASET_PATH,
        help="Output CSV path.",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    args.output.parent.mkdir(parents=True, exist_ok=True)

    factory = SyntheticTransactionFactory()
    records = [factory.create() for _ in range(args.rows)]
    frame = pd.DataFrame.from_records(records)
    frame.to_csv(args.output, index=False)
    print(f"Generated {len(frame)} rows at {args.output}")


if __name__ == "__main__":
    main()
