import os
from celery import Celery


os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'config.settings')

app = Celery('electronics_online')


app.config_from_object('django.conf:settings', namespace='CELERY')


app.autodiscover_tasks()


app.conf.update(
    broker_url='redis://redis:6379/0',
    result_backend='django-db',
    result_extended=True,
    task_serializer='json',
    accept_content=['json'],
    result_serializer='json',
    timezone='UTC',
    enable_utc=True,
    beat_scheduler='django_celery_beat.schedulers:DatabaseScheduler',
)
