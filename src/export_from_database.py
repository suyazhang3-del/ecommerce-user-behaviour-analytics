"""Export authorised event data using credentials stored outside source code."""

from __future__ import annotations

import argparse
import os
import re
from pathlib import Path

import pandas as pd
from dotenv import load_dotenv
from sqlalchemy import create_engine


SAFE_IDENTIFIER = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()

    load_dotenv()
    database_url = os.getenv("TMALL_DATABASE_URL")
    table = os.getenv("TMALL_SOURCE_TABLE", "userbehavior")
    if not database_url:
        raise RuntimeError("TMALL_DATABASE_URL is missing. Copy .env.example to .env and configure it locally.")
    if not SAFE_IDENTIFIER.fullmatch(table):
        raise ValueError("TMALL_SOURCE_TABLE contains unsupported characters.")

    engine = create_engine(database_url)
    query = f"SELECT user_id, product_id, category, be_type, create_time FROM {table}"
    frame = pd.read_sql(query, engine)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.output, index=False)
    print(f"Exported {len(frame):,} authorised rows to {args.output}")


if __name__ == "__main__":
    main()

