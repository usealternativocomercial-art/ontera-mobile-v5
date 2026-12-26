FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 PIP_NO_CACHE_DIR=1 TZ=America/Sao_Paulo

WORKDIR /app

RUN apt-get update && apt-get install -y --no-install-recommends nginx ca-certificates tzdata && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 10001 --shell /usr/sbin/nologin ontera

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app.py mobile.css modelo.docx nginx.conf.template run_server.py ./

COPY apple-touch-icon.png icon-192.png icon-512.png icon-maskable-512.png manifest.webmanifest offline.html pwa-sw.js register.js ./pwa/

COPY config.toml ./.streamlit/config.toml

RUN chown -R ontera:ontera /app

USER ontera

EXPOSE 8080

CMD ["python","run_server.py"]
