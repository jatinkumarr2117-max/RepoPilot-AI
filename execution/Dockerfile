
FROM python:3.12-slim

WORKDIR /workspace

RUN useradd --create-home --uid 10001 runner

COPY execution/requirements.txt /tmp/requirements.txt

RUN pip install --no-cache-dir -r /tmp/requirements.txt \
    && rm /tmp/requirements.txt

# Copy execution code and automated tests into the image
COPY execution/ /workspace/execution/
COPY tests/ /workspace/tests/

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1
ENV PYTEST_ADDOPTS=""

USER 10001:10001

CMD ["python", "-m", "pytest", "/workspace/tests", "-v", "-p", "no:cacheprovider"]
