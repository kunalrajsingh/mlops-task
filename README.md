# MLOps Task

## Overview
This project implements a simple MLOps-style batch pipeline:
- Loads config from YAML
- Processes OHLCV data
- Computes rolling mean
- Generates trading signal
- Outputs metrics and logs

## Run locally
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log

## Run with Docker
docker build -t mlops-task .
docker run --rm mlops-task

## Sample Output
{
  "version": "v1",
  "rows_processed": 9996,
  "metric": "signal_rate",
  "value": 0.4991,
  "latency_ms": 136,
  "seed": 42,
  "status": "success"
}