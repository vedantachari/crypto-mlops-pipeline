import argparse
import json
import logging
import sys
import time
from pathlib import Path
import random
import numpy as np
import pandas as pd
import yaml

def setup_logging(log_file: str):
    p = Path(log_file)
    p.parent.mkdir(parents=True, exist_ok=True)
    handlers = [logging.FileHandler(str(p)), logging.StreamHandler(sys.stdout)]
    logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s", handlers=handlers)

def load_config(path: str):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Config not found: {path}")
    with open(p, "r") as f:
        conf = yaml.safe_load(f)
    if not isinstance(conf, dict):
        raise ValueError("Config file must be a mapping (YAML dictionary)")
    required = {"seed", "window", "version"}
    if not required.issubset(conf.keys()):
        missing = ", ".join(sorted(required - set(conf.keys())))
        raise ValueError(f"Config missing required keys: {missing}")
    return conf

def read_input_csv(path: str):
    p = Path(path)
    if not p.exists():
        raise FileNotFoundError(f"Input CSV not found: {path}")
    df = pd.read_csv(p)
    if df.shape[0] == 0:
        raise ValueError("Input CSV is empty")
    if "close" not in df.columns:
        raise ValueError("Input CSV must contain a 'close' column")
    return df

def compute_signals(df: pd.DataFrame, window: int):
    df = df.copy()
    df["rolling_mean"] = df["close"].rolling(window=window, min_periods=1).mean()
    df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)
    return df

def write_metrics(path: str, payload: dict):
    p = Path(path)
    p.parent.mkdir(parents=True, exist_ok=True)
    with open(p, "w") as f:
        json.dump(payload, f, indent=2)

def write_error(path: str, version: str, message: str):
    payload = {"version": version or "v1", "status": "error", "error_message": message}
    try:
        write_metrics(path, payload)
    except Exception:
        pass

def parse_args():
    parser = argparse.ArgumentParser(description="Simple rolling-mean signal generator")
    parser.add_argument("--input", required=True, help="Path to input CSV file")
    parser.add_argument("--config", required=True, help="Path to YAML config file")
    parser.add_argument("--output", required=True, help="Path to write metrics JSON")
    parser.add_argument("--log-file", required=True, help="Path to write logs")
    return parser.parse_args()

def main():
    start_ts = time.time()
    args = parse_args()
    setup_logging(args.log_file)
    version = None
    try:
        logging.info("Starting job")
        conf = load_config(args.config)
        seed = int(conf["seed"])
        window = int(conf["window"])
        version = str(conf["version"])
        logging.info(f"Config loaded: version={version} window={window} seed={seed}")

        random.seed(seed)
        np.random.seed(seed)

        df = read_input_csv(args.input)
        logging.info(f"Loaded {len(df)} rows from {args.input}")

        df = compute_signals(df, window)
        rows = int(len(df))
        signal_rate = float(df["signal"].mean())
        elapsed_ms = int((time.time() - start_ts) * 1000)

        metrics = {
            "version": version,
            "rows_processed": rows,
            "metric": "signal_rate",
            "value": round(signal_rate, 4),
            "latency_ms": elapsed_ms,
            "seed": seed,
            "status": "success",
        }

        write_metrics(args.output, metrics)
        logging.info(f"Processed {rows} rows, signal_rate={metrics['value']}")
        logging.info(f"Job finished in {elapsed_ms}ms")
        print(json.dumps(metrics))
        sys.exit(0)

    except Exception as exc:
        logging.exception("Job failed")
        err_msg = str(exc)
        write_error(args.output, version, err_msg)
        logging.error(f"Failed: {err_msg}")
        sys.exit(2)

if __name__ == "__main__":
    main()