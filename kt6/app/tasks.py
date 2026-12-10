import logging

from app.celery_app import celery

log = logging.getLogger(__name__)


@celery.task
def notify_todo_created(todo_id: int, title: str) -> str:
    msg = f"Notification: todo #{todo_id} '{title}' created"
    log.warning(msg)
    return msg
