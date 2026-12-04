"""Acesso à rede pelos scripts: usa o curl do sistema (o Python do macOS falha no TLS com alguns servidores, como o OSRM)."""
import json, os, subprocess, time

# servidor de rotas: o público por padrão; OSRM_URL=http://localhost:5000 usa o servidor local (fontes/osm, Docker)
OSRM = os.environ.get("OSRM_URL", "https://router.project-osrm.org").rstrip("/")


def get_json(url, tentativas=4, timeout=90):
    for i in range(tentativas):
        r = subprocess.run(["curl", "-s", "-m", str(timeout), "-A", "claude-transport-analysis", url], capture_output=True, text=True)
        if r.returncode == 0 and r.stdout.strip():
            try:
                return json.loads(r.stdout)
            except json.JSONDecodeError:
                pass
        time.sleep(3 * (i + 1))
    raise RuntimeError(f"falha ao buscar {url[:120]}")
