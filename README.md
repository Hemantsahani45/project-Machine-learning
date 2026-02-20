# mlops-task

**Setup**

- Create a Python virtual environment (recommended) and install dependencies:

```bash
python -m venv .venv
source .venv/bin/activate    # Linux/macOS
.venv\Scripts\activate     # Windows (cmd)
pip install -r requirements.txt
```

**Local run**

Run the processing script locally (writes `metrics.json`, `metrics_processed.csv`, `metrics_stats.json`, and `run.log`):

```bash
python run.py --input data.csv --config config.yaml --output metrics.json --log-file run.log
```

After running you'll find:
- `metrics.json` — summary JSON output (requested `--output` file)
- `metrics_processed.csv` — processed CSV (derived from `metrics.json` base name)
- `metrics_stats.json` — detailed numeric stats
- `run.log` — log file

**Docker**

Build the image:

```bash
docker build -t mlops-task .
```

Run the container (writes outputs inside container):

```bash
docker run --rm mlops-task
```

To persist outputs to the host (Windows example):

```powershell
docker run --rm -v "%cd%":/app mlops-task
```

**Example `metrics.json` output**

```json
{
  "version": "v1",
  "rows_processed": 100,
  "metric": "signal_rate",
  "value": 0.5123,
  "latency_ms": 125,
  "seed": 42,
  "status": "success"
}
```

Note: the actual `rows_processed`, `value`, and `latency_ms` will depend on `data.csv` and your machine.

**Dependencies**

- pandas
- numpy
- pyyaml
# mlops-task

Minimal project scaffold created by assistant.

## Run

Install requirements and run:

```bash
pip install -r requirements.txt
python run.py
```

## Docker

Build and run:

```bash
docker build -t mlops-task .
docker run --rm mlops-task
```
