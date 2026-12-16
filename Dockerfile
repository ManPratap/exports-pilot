FROM python:3.12-slim
WORKDIR /srv
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
ENV PYTHONPATH=/srv/service
RUN useradd --system --no-create-home app
USER app
CMD ["python", "-m", "exports.api"]
