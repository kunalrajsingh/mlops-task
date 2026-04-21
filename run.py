import argparse
import pandas as pd
import yaml
import json
import time
import logging
import sys

def setup_logging(log_file):
    logging.basicConfig(
        filename=log_file,
        level=logging.INFO,
        format="%(asctime)s - %(levelname)s - %(message)s"
    )

def main():
    parser = argparse.ArgumentParser(description="MLOps Task Pipeline")

    parser.add_argument("--input", required=True)
    parser.add_argument("--config", required=True)
    parser.add_argument("--output", required=True)
    parser.add_argument("--log-file", required=True)

    args = parser.parse_args()

    start_time = time.time()

    # default result template (used for both success and error)
    result = {
        "version": "v1",
        "rows_processed": 0,
        "metric": "signal_rate",
        "value": None,
        "latency_ms": 0,
        "seed": None,
        "status": "error"
    }

    try:
        # setup logging
        setup_logging(args.log_file)
        logging.info("Starting pipeline")

        # load config
        with open(args.config, "r") as f:
            config = yaml.safe_load(f)

        seed = config.get("seed", 42)
        window = config.get("window", 5)
        version = config.get("version", "v1")

        result["seed"] = seed
        result["version"] = version

        # read dataset
        df = pd.read_csv(args.input, encoding="utf-8")

        required_cols = ["timestamp", "open", "high", "low", "close", "volume_btc", "volume_usd"]
        for col in required_cols:
            if col not in df.columns:
                raise ValueError(f"Missing column: {col}")

        # compute rolling mean
        df["rolling_mean"] = df["close"].rolling(window=window).mean()

        # drop NaN rows
        df = df.dropna()

        if len(df) == 0:
            raise ValueError("No data after rolling window")

        # compute signal
        df["signal"] = (df["close"] > df["rolling_mean"]).astype(int)

        signal_rate = df["signal"].mean()

        # fill result
        result.update({
            "rows_processed": int(len(df)),
            "value": float(round(signal_rate, 4)),
            "latency_ms": int((time.time() - start_time) * 1000),
            "status": "success"
        })

        logging.info("Pipeline completed successfully")

    except Exception as e:
        result.update({
            "latency_ms": int((time.time() - start_time) * 1000),
            "status": "error",
            "error_message": str(e)
        })

        logging.error(f"Error occurred: {str(e)}")

    finally:
        # ALWAYS write metrics.json
        try:
            with open(args.output, "w") as f:
                json.dump(result, f)
        except Exception as write_error:
            print(f"Failed to write output file: {write_error}", file=sys.stderr)

        # ALWAYS print result
        print(json.dumps(result))


if __name__ == "__main__":
    main()