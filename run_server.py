"""Supervise both application and PWA reverse proxy in a single container."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parent

def public_port():
    raw = os.environ.get('PORT', '8080')
    try:
        port = int(raw)
    except ValueError as exc:
        raise SystemExit('PORT precisa ser numérico.') from exc
    if not 1024 <= port <= 65535 or port == 8501:
        raise SystemExit('PORT deve estar entre 1024 e 65535, exceto 8501.')
    return port

def create_nginx_config(port):
    for suffix in ('client', 'proxy', 'fastcgi', 'uwsgi', 'scgi'):
        Path('/tmp/ontera-nginx', suffix).mkdir(parents=True, exist_ok=True)
    path = Path('/tmp/ontera-nginx.conf')
    path.write_text((ROOT / 'nginx.conf.template').read_text().replace('__PORT__', str(port)))
    return path

def main():
    missing = [key for key in ('DATABASE_URL', 'ADMIN_PASSWORD') if not os.environ.get(key)]
    if missing:
        raise SystemExit('Configure as variáveis do servidor: ' + ', '.join(missing))
    port = public_port()
    conf = create_nginx_config(port)
    subprocess.run(['nginx', '-t', '-e', '/dev/stderr', '-c', str(conf), '-p', '/tmp'], check=True)
    workers = []
    stopping = False
    def stop(*_):
        nonlocal stopping
        stopping = True
        for worker in workers:
            if worker.poll() is None:
                worker.terminate()
    signal.signal(signal.SIGTERM, stop)
    signal.signal(signal.SIGINT, stop)
    try:
        workers.append(subprocess.Popen([sys.executable, '-m', 'streamlit', 'run', 'app.py',
            '--server.address=127.0.0.1', '--server.port=8501', '--server.headless=true'],
            cwd=ROOT))
        workers.append(subprocess.Popen(['nginx', '-e', '/dev/stderr', '-c', str(conf), '-p', '/tmp', '-g', 'daemon off;']))
        while not stopping:
            for worker in workers:
                if worker.poll() is not None:
                    raise SystemExit(worker.returncode or 1)
            time.sleep(.4)
    finally:
        stop()
        for worker in workers:
            try:
                worker.wait(timeout=8)
            except subprocess.TimeoutExpired:
                worker.kill()
                worker.wait()

if __name__=='__main__':
    main()
