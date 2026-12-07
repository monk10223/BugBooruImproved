FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

RUN addgroup --system app && adduser --system --ingroup app app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY --chown=app:app . .

# Create the volume mount points owned by the app user
RUN mkdir -p /app/staticfiles /app/media && chown app:app /app/staticfiles /app/media

USER app
EXPOSE 8000

CMD ["gunicorn", "bugbooruimproved.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3"]