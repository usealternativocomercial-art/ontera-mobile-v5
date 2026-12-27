"""Supervise both application and PWA reverse proxy in a single container."""
import os
from pathlib import Path
import signal
import subprocess
import sys
import time
from urllib.request import build_opener, ProxyHandler
from urllib.error import URLError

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

def wait_for_streamlit(worker, is_stopping, timeout=120):
    """Wait for the actual HTTP health endpoint before exposing nginx."""
    endpoint = 'http://127.0.0.1:8501/_stcore/health'
    # This is exclusively a loopback request, never an external HTTP proxy.
    opener = build_opener(ProxyHandler({}))
    deadline = time.monotonic() + timeout
    while not is_stopping():
        code = worker.poll()
        if code is not None:
            raise SystemExit(f'Streamlit terminou antes de ficar pronto (código {code}).')
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            raise SystemExit('Streamlit não respondeu ao health check no prazo de inicialização.')
        try:
            with opener.open(endpoint, timeout=min(2, remaining)) as response:
                if response.status == 200 and response.read(32).strip().lower() == b'ok':
                    print('ONTERA: Streamlit pronto; liberando o acesso pelo Nginx.', flush=True)
                    return True
        except (URLError, OSError, ValueError):
            pass
        time.sleep(min(0.4, max(0, deadline - time.monotonic())))
    return False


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
        print('ONTERA: aguardando a inicialização do Streamlit...', flush=True)
        if not wait_for_streamlit(workers[0], lambda: stopping) or stopping:
            return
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
