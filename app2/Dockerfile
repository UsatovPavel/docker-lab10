FROM docker.io/library/python:3.12-alpine

WORKDIR /app
COPY app2/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && adduser -S www

COPY app2/app2.py ./app2/app2.py
COPY storage/ ./storage/
USER www
EXPOSE 8080

# Use the correct module and an unprivileged, configurable port.
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 2 --access-logfile - --error-logfile - app2.app2:app"]
