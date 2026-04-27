FROM python:3.12-slim

WORKDIR /app

# gcc necessário para libs com extensões C (numpy, etc.)
RUN apt-get update && apt-get install -y --no-install-recommends \
    gcc \
    && rm -rf /var/lib/apt/lists/*

COPY app/requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

RUN useradd -m runner
USER runner

COPY --chown=runner:runner app/ .

EXPOSE 6543

# -w 1: worker único garante namespace compartilhado entre requisições
# --timeout 30: abandona workers travados
CMD ["gunicorn", "-w", "1", "-b", "0.0.0.0:6543", "--timeout", "30", "app:app"]
