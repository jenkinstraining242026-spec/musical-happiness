from app import app

client = app.test_client()


def test_health():
    assert client.get("/health").get_json() == {"status": "ok"}


def test_formations():
    codes = [f["code"] for f in client.get("/formations").get_json()]
    assert "MG708" in codes


def test_formation_inconnue():
    assert client.get("/formations/XXX").status_code == 404


def test_devis_groupe():
    r = client.get("/devis?code=MG708&participants=3")
    assert r.get_json()["total"] == 5103.0


def test_devis_invalide():
    assert client.get("/devis?code=MG708&participants=0").status_code == 400
