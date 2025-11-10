"""
RQ worker to run ETL and analytics jobs asynchronously.
Usage:
  # Terminal 1: start Redis
  redis-server
  # Terminal 2: start worker
  python -m tasks.worker
  # Enqueue job from code:
  #   from rq import Queue; from redis import Redis
  #   q = Queue(connection=Redis()); q.enqueue('tasks.worker.run_hotspot_daily', days=7)
"""
import os
import subprocess
from rq import Worker, Queue, Connection  # [web:10]
from redis import Redis  # [web:10]

# Job functions (callable by RQ)
def run_etl_calls(input_path: str):
    cmd = ["python", "-m", "pipelines.etl_calls", "--input", input_path]
    return subprocess.run(cmd, check=False).returncode  # [web:10]

def run_hotspot_daily(days: int = 7, out: str = "./data/tiles/kde_latest.geojson"):
    cmd = ["python", "-m", "pipelines.hotspot_daily", "--days", str(days), "--out", out]
    return subprocess.run(cmd, check=False).returncode  # [web:7]

def run_alerts_daily(days: int = 14):
    cmd = ["python", "-m", "pipelines.alerts_daily", "--days", str(days)]
    return subprocess.run(cmd, check=False).returncode  # [web:2][web:19]

def run_build_features(start: str, end: str, out: str):
    cmd = ["python", "-m", "pipelines.build_features", "--start", start, "--end", end, "--out", out]
    return subprocess.run(cmd, check=False).returncode  # [web:15]

def run_train_models(features: str, outdir: str):
    cmd = ["python", "-m", "pipelines.train_models", "--features", features, "--outdir", outdir]
    return subprocess.run(cmd, check=False).returncode  # [web:8]

def run_predict(features: str, models: str, out: str = "db"):
    cmd = ["python", "-m", "pipelines.predict", "--features", features, "--models", models, "--out", out]
    return subprocess.run(cmd, check=False).returncode  # [web:15]

def main():
    redis_url = os.getenv("REDIS_URL", "redis://localhost:6379/0")
    conn = Redis.from_url(redis_url)
    with Connection(conn):
        worker = Worker([Queue("default")])
        worker.work(with_scheduler=True)

if __name__ == "__main__":
    main()
