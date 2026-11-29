"""Contrôle de santé utilisé par Docker (HEALTHCHECK) : code 0 si /health répond 200."""
import sys
import urllib.request

try:
    with urllib.request.urlopen("http://127.0.0.1:5000/health", timeout=2) as r:  # nosec B310
        sys.exit(0 if r.status == 200 else 1)
except Exception:
    sys.exit(1)
