#!/usr/bin/env python3
import argparse
import pandas as pd
import numpy as np
import yaml
import json
import logging
import time
import sys
import os
import random


def ensure_parent_dir(path: str):
    if not path:
        return
    parent = os.path.dirname(path)
    if parent:
        os.makedirs(parent, exist_ok=True)


def load_config(path):
    with open(path, "r", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def setup_logging(log_file: str):
    # ensure parent directory for log file exists
    parent = os.path.dirname(log_file)
    if parent:
        os.makedirs(parent, exist_ok=True)
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s",
    )


def compute_rolling_means(df: pd.DataFrame, window: int) -> pd.DataFrame:
    df_out = df.copy()
    # compute rolling mean specifically for `close` column
    if "close" in df_out.columns:
        df_out["rolling_mean"] = df_out["close"].rolling(window=window, min_periods=1).mean()
        logging.info(f"Rolling mean calculated with window={window}")
    else:
        # fallback: no-op if 'close' missing (higher-level validation already checks for this)
        df_out["rolling_mean"] = np.nan
    return df_out


def compute_stats(df: pd.DataFrame) -> dict:
    numeric = df.select_dtypes(include=[np.number])
    stats = {}
    for col in numeric.columns:
        stats[col] = {
            "mean": float(numeric[col].mean()),
            "std": float(numeric[col].std()),
            "min": float(numeric[col].min()),
            "max": float(numeric[col].max()),
        }
    stats["rows"] = int(len(df))
    return stats


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--input", default="data.csv")
    parser.add_argument("--config", default="config.yaml")
    parser.add_argument("--output", default="metrics.json")
    parser.add_argument("--log-file", default="run.log")

    args = parser.parse_args()
    setup_logging(args.log_file)
    logging.info("Job started")
    start_time = time.time()

    try:
        with open(args.config, "r") as f:
            config = yaml.safe_load(f)

        seed = config["seed"]
        window = config["window"]
        version = config["version"]

        np.random.seed(seed)

        logging.info(f"Config loaded: seed={seed}, window={window}, version={version}")

    except Exception as e:
        error_output = {
            "version": "v1",
            "status": "error",
            "error_message": f"Invalid config file: {str(e)}"
        }
        with open(args.output, "w") as f:
            json.dump(error_output, f, indent=2)
        sys.exit(1)

    try:
        if not os.path.exists(args.input):
            raise FileNotFoundError("Input file not found")

        df = pd.read_csv(args.input)
        # Normalize column names to lowercase for consistency
        df.columns = df.columns.str.lower()

        if df.empty:
            raise ValueError("Input file is empty")

        if "close" not in df.columns:
            raise ValueError("Missing required 'close' column")

        logging.info(f"Data loaded: {len(df)} rows")

    except Exception as e:
        error_output = {
            "version": version,
            "status": "error",
            "error_message": str(e)
        }
        with open(args.output, "w") as f:
            json.dump(error_output, f, indent=2)
        logging.error(str(e))
        sys.exit(1)

    logging.info("Computing rolling means with window=%s", window)
    df_out = compute_rolling_means(df, int(window) if window is not None else 1)

    # Generate trading signals: 1 when close > rolling_mean, else 0
    df_out["signal"] = np.where(df_out["close"] > df_out["rolling_mean"], 1, 0)
    logging.info("Signals generated")

    # Add a reproducible random column to demonstrate seed usage
    df_out["random_sample"] = np.random.RandomState(seed).rand(len(df_out)) if seed is not None else np.random.rand(len(df_out))

    # Metrics
    rows_processed = len(df_out)
    signal_rate = float(df_out["signal"].mean())
    latency_ms = int((time.time() - start_time) * 1000)
    logging.info(f"Metrics: signal_rate={signal_rate}, rows_processed={rows_processed}")

    processed_csv_path = os.path.splitext(args.output)[0] + "_processed.csv"
    logging.info("Saving processed data to %s", processed_csv_path)
    ensure_parent_dir(processed_csv_path)
    df_out.to_csv(processed_csv_path, index=False)

    stats_path = os.path.splitext(args.output)[0] + "_stats.json"
    logging.info("Computing stats and saving to %s", stats_path)
    ensure_parent_dir(stats_path)
    stats = compute_stats(df_out)
    with open(stats_path, "w", encoding="utf-8") as fh:
        json.dump(stats, fh, indent=2)

    # Create JSON output summarizing metrics
    output = {
        "version": version,
        "rows_processed": rows_processed,
        "metric": "signal_rate",
        "value": round(float(signal_rate), 4),
        "latency_ms": latency_ms,
        "seed": seed,
        "status": "success"
    }

    ensure_parent_dir(args.output)
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(output, f, indent=2)

    print(json.dumps(output, indent=2))

    logging.info(f"Job completed successfully in {latency_ms}ms")

    elapsed = time.time() - start_time
    logging.info("Finished in %.2f seconds", elapsed)


if __name__ == "__main__":
    main()
