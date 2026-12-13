FROM python:3.12-slim

# Don't write .pyc files; flush logs straight to stdout
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt gunicorn==23.0.0

COPY . .

# Run as a non-root user (least privilege)
RUN useradd --create-home --uid 10001 appuser
USER appuser

EXPOSE 5000
# One worker on purpose: carts are kept in memory, so extra workers
# would each have their own carts (a monolith scaling limitation to discuss).
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "1", "--threads", "4", "app:app"]
