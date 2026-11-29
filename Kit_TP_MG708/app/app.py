"""API web du catalogue de formations (fil rouge des TP)."""
import json
import logging
import os
import time
from datetime import datetime, timezone

from flask import Flask, g, jsonify, request

from catalogue import FORMATIONS, prix_total, trouver

app = Flask(__name__)

# Journaux structurés : une ligne JSON par requête (TP 5, ELK)
journal = logging.getLogger("catalogue")
journal.setLevel(logging.INFO)
journal.addHandler(logging.StreamHandler())
if os.getenv("LOG_FILE"):
    journal.addHandler(logging.FileHandler(os.environ["LOG_FILE"]))


def lire_formations():
    """Formations depuis PostgreSQL si DATABASE_URL est défini (TP 4), sinon en mémoire."""
    url = os.getenv("DATABASE_URL")
    if not url:
        return FORMATIONS
    import psycopg
    from psycopg.rows import dict_row
    with psycopg.connect(url, row_factory=dict_row) as conn:
        lignes = conn.execute("SELECT * FROM formation ORDER BY code").fetchall()
    # Les colonnes ajoutées par Liquibase apparaissent sans modifier le code.
    return [{k: (float(v) if k == "prix" else v) for k, v in ligne.items()} for ligne in lignes]


@app.before_request
def debut():
    g.debut = time.perf_counter()


@app.after_request
def journaliser(reponse):
    journal.info(json.dumps({
        "@timestamp": datetime.now(timezone.utc).isoformat(),
        "niveau": "ERROR" if reponse.status_code >= 500 else "INFO",
        "service": "catalogue",
        "version": os.getenv("APP_VERSION", "dev"),
        "methode": request.method,
        "route": request.path,
        "statut": reponse.status_code,
        "duree_ms": round((time.perf_counter() - g.debut) * 1000, 1),
    }, ensure_ascii=False))
    return reponse


@app.get("/")
def accueil():
    return jsonify(application="catalogue", version=os.getenv("APP_VERSION", "dev"))


@app.get("/health")
def sante():
    return jsonify(status="ok")


@app.get("/formations")
def formations():
    return jsonify(lire_formations())


@app.get("/formations/<code>")
def formation(code):
    f = trouver(code, lire_formations())
    if f is None:
        return jsonify(erreur=f"Formation {code} introuvable"), 404
    return jsonify(f)


@app.get("/devis")
def devis():
    f = trouver(request.args.get("code", ""), lire_formations())
    if f is None:
        return jsonify(erreur="Code de formation inconnu"), 404
    try:
        participants = int(request.args.get("participants", "1"))
        total = prix_total(float(f["prix"]), participants)
    except ValueError as e:
        return jsonify(erreur=str(e)), 400
    return jsonify(code=f["code"], participants=participants, total=total)


@app.get("/simuler-erreur")
def simuler_erreur():
    # TP 5 uniquement : produit une erreur serveur visible dans les journaux.
    return jsonify(erreur="Erreur simulée"), 500
