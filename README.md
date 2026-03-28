# MLOps Batch Job - Task 0

A minimal MLOps-style batch job in Python that computes a rolling mean, generates a binary signal from it, and demonstrates reproducibility, observability, and deployment readiness.

## Project Structure
- `run.py`: The core batch job script.
- `config.yaml`: Configuration parameters for execution (`seed`, `window`, `version`).
- `data.csv`: Provided 10,000 row OHLCV dataset.
- `requirements.txt`: Python package dependencies (`pandas`, `PyYAML`).
- `Dockerfile`: Containerizes the batch job using `python:3.9-slim`.

## Setup & Local Run Instructions

**1. Install Dependencies**
```bash
pip install -r requirements.txt
```

**2. Run the Batch Job**
```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

## Docker Build & Run Commands

You can build and execute this job using Docker. The Docker container includes the dataset (`data.csv`) and configuration (`config.yaml`).

**1. Build the Docker Image**
```bash
docker build -t mlops-task .
```

**2. Run the Docker Container**
*(Runs the job, produces `metrics.json` and `run.log` inside the container, prints `metrics.json` to stdout, and exits with code 0 on success)*
```bash
docker run --rm mlops-task
```

## Example `metrics.json`

The metrics output is structurally guaranteed to provide specific keys. It is written to your `--output` path and printed to `stdout`. Here is an example resulting from a successful execution:

```json
{
    "version": "v1",
    "rows_processed": 10000,
    "metric": "signal_rate",
    "value": 0.5074,
    "latency_ms": 22,
    "seed": 42,
    "status": "success"
}
```

If an error or validation failure occurs, the program exits forcefully and logs:
```json
{
    "version": "v1",
    "status": "error",
    "error_message": "Description of what went wrong"
}
```
