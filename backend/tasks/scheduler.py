"""
APScheduler-based scheduler for recurring jobs.
Usage:
  export FLASK_ENV=production  # optional
  python -m tasks.scheduler
"""
import os
import logging
from datetime import datetime, timedelta
from apscheduler.schedulers.blocking import BlockingScheduler  # [web:10]
from apscheduler.triggers.cron import CronTrigger  # [web:10]
from apscheduler.triggers.interval import IntervalTrigger  # [web:10]

# Pipelines to call
def job_hotspots():
    # last 7 days KDE
    os.system("python -m pipelines.hotspot_daily --days 7 --out ./data/tiles/kde_latest.geojson")  # [web:7]

def job_alerts():
    # last 14 days scan
    os.system("python -m pipelines.alerts_daily --days 14")  # [web:2][web:19]

def job_features_models():
    # nightly features build and model refresh (example window = 30 days)
    os.system("python -m pipelines.build_features --start $(date -u -d '30 days ago' +%F) --end $(date -u +%F) --out ./data/features/tract_hourly.parquet")  # [web:15]
    os.system("python -m pipelines.train_models --features ./data/features/tract_hourly.parquet --outdir ./models_store")  # [web:8]

def main():
    logging.basicConfig(level=logging.INFO)
    sched = BlockingScheduler(timezone="UTC")

    # Hotspots every day at 02:05 UTC
    sched.add_job(job_hotspots, CronTrigger(hour=2, minute=5))  # [web:10]

    # Alerts every day at 02:20 UTC
    sched.add_job(job_alerts, CronTrigger(hour=2, minute=20))  # [web:10]

    # Features + models every day at 02:40 UTC
    sched.add_job(job_features_models, CronTrigger(hour=2, minute=40))  # [web:10]

    logging.info("Scheduler started")
    try:
        sched.start()
    except (KeyboardInterrupt, SystemExit):
        logging.info("Scheduler stopped")

if __name__ == "__main__":
    main()
