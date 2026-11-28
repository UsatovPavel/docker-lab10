FROM docker.io/library/python:3.12-alpine

WORKDIR /app
COPY app1/requirements.txt /tmp/requirements.txt
RUN pip install --no-cache-dir -r /tmp/requirements.txt && adduser -S www

# Build from the repository root to include the shared HTML template.
COPY app1/app1.py ./app1/app1.py
COPY storage/ ./storage/
USER www
EXPOSE 8080

# exec forwards SIGTERM; PORT can override the default unprivileged port.
CMD ["sh", "-c", "exec gunicorn --bind 0.0.0.0:${PORT:-8080} --workers 1 --threads 2 --access-logfile - --error-logfile - app1.app1:app"]
