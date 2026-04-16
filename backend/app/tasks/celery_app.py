import os
from celery import Celery

# Read broker URL from environment, or use default from docker-compose
broker_url = os.environ.get("CELERY_BROKER_URL", "redis://redis:6379/0")
backend_url = os.environ.get("CELERY_RESULT_BACKEND", "redis://redis:6379/1")

celery_app = Celery(
    "upsc_worker",
    broker=broker_url,
    backend=backend_url,
    include=["app.tasks"]
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
)

@celery_app.task
def test_task():
    return {"status": "success", "message": "Celery is working!"}
