FROM python:3.10-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    SERVICE_WORKDIR=/app \
    PYTHON_VENV=/opt/.venv

WORKDIR $SERVICE_WORKDIR

RUN apt-get update && apt-get install -y --no-install-recommends \
        libpq-dev \
        locales \         
    && rm -rf /var/lib/apt/lists/* \
    && locale-gen en_US.UTF-8

RUN python -m venv $PYTHON_VENV
ENV PATH="$PYTHON_VENV/bin:$PATH"

COPY requirements.txt .
RUN pip install --upgrade pip \
    && pip install --no-cache-dir -r requirements.txt

COPY . .

RUN chmod +x ./docker/entrypoint.sh
ENTRYPOINT [ "./docker/entrypoint.sh" ]

EXPOSE 8000

