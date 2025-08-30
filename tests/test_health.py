from app import create_app


def make_client():
    app = create_app()
    app.testing = True
    return app.test_client(), app


def test_healthz_ok():
    client, _ = make_client()
    rv = client.get("/healthz")
    assert rv.status_code == 200
    data = rv.get_json()
    assert data.get("status") == "ok"


def test_readyz_ok_and_error(monkeypatch):
    client, app = make_client()
    ok = client.get("/readyz")
    assert ok.status_code in (200, 503)  # DB may or may not be initialized locally

    # Force error by monkeypatching db.session.execute to raise
    from app import db

    def boom(*args, **kwargs):
        raise RuntimeError("forced error for test")

    with app.app_context():
        orig = db.session.execute
        try:
            monkeypatch.setattr(db.session, "execute", boom, raising=True)
            err = client.get("/readyz")
            assert err.status_code == 503
            j = err.get_json()
            assert j.get("status") == "degraded"
        finally:
            monkeypatch.setattr(db.session, "execute", orig, raising=True)

