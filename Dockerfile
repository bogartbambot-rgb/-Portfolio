FROM python:3.13-slim
ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PIP_NO_CACHE_DIR=1
WORKDIR /app
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt && useradd --create-home --uid 10001 folio
COPY portfolio ./portfolio
COPY manage.py railway_start.py ./
USER folio
EXPOSE 8000
CMD ["python", "railway_start.py"]
