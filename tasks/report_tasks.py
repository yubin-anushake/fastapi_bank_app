import random
from celery_worker import celery_app


@celery_app.task(
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5}
)
def send_email(self):

    try:

        if random.choice([True, False]):

            raise Exception("Email service unavailable")

        print("Email sent successfully")

        return "success"

    except Exception as e:

        print(f"Retry attempt: {self.request.retries}")

        raise self.retry(
            exc=e,
            countdown=5
        )