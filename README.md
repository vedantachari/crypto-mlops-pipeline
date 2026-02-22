# MLOps Internship Round-0 Task

This project implements a small data processing pipeline as part of the internship technical assessment.

The script reads price data from a CSV file, applies a rolling mean strategy, generates simple trading signals, and outputs basic metrics. Everything is configurable via a YAML file and can be run locally or inside Docker.

---

## Project Structure

├── run.py \
├── config.yaml \
├── data.csv \
├── requirements.txt \
├── Dockerfile \
└── README.md

---

## Requirements

- Python 3.9+
- Docker (optional, for containerized run)

Python dependencies are listed in `requirements.txt`.

---

## Local Run

First install dependencies:
`pip install -r requirements.txt`

Then run:
`python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log`

After running, you should see:

- `metrics.json` - final output metrics
- `run.log` - execution logs
- Metrics JSON printed to terminal

---

## Docker Run

Build the image:
`docker build -t mlops-task .`

Run the container:
`docker run --rm mlops-task`

To save output files on your machine:
`docker run --rm -v $(pwd):/app mlops-task`

This will create `metrics.json` and `run.log` in the current folder.

---

## Config

`config.yaml` contains:

- `seed` – random seed for reproducibility
- `window` – rolling mean window size
- `version` – version string included in output

---

## Output

On success, `metrics.json` looks like:

```bash
{
"version": "v1",
"rows_processed": 10000,
"metric": "signal_rate",
"value": 0.4987,
"latency_ms": 120,
"seed": 42,
"status": "success"
}
```

If any error occurs, the same file will contain:

```bash
{
"version": "v1",
"status": "error",
"error_message": "..."
}
```
