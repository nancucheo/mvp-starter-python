"""Healthchecks (ADR-ST-015): liveness y readiness con formato application/health+json."""

from types import SimpleNamespace

from fastapi.testclient import TestClient

from principal import crear_app


class _Sentencia:
    def __init__(self, falla: bool) -> None:
        self.falla = falla

    async def first(self) -> object:
        if self.falla:
            raise ConnectionError("detalle interno de D1")
        return {"1": 1}


class _BaseDeDatos:
    def __init__(self, falla: bool = False) -> None:
        self.falla = falla

    def prepare(self, sql: str) -> _Sentencia:
        assert sql == "SELECT 1"
        return _Sentencia(self.falla)


def _cliente_con_entorno(**entorno: object) -> TestClient:
    app = crear_app()

    async def con_entorno(scope, receive, send):  # type: ignore[no-untyped-def]
        scope["env"] = SimpleNamespace(**entorno)
        await app(scope, receive, send)

    return TestClient(con_entorno)


def test_livez_responde_pass_sin_consultar_d1(cliente: TestClient) -> None:
    respuesta = cliente.get("/api/livez")
    assert respuesta.status_code == 200
    assert respuesta.headers["content-type"] == "application/health+json"
    assert respuesta.headers["cache-control"] == "no-store"
    cuerpo = respuesta.json()
    assert cuerpo["status"] == "pass"
    assert cuerpo["version"] == "0.1.0"
    assert cuerpo["checks"]["reloj"][0]["componentType"] == "system"


def test_readyz_pasa_cuando_d1_responde() -> None:
    respuesta = _cliente_con_entorno(DB=_BaseDeDatos()).get("/api/readyz")
    assert respuesta.status_code == 200
    assert respuesta.json()["checks"]["d1"][0] == {
        "status": "pass",
        "componentType": "datastore",
        "time": respuesta.json()["checks"]["d1"][0]["time"],
    }


def test_readyz_responde_503_sin_detalle_interno(capsys) -> None:  # type: ignore[no-untyped-def]
    respuesta = _cliente_con_entorno(DB=_BaseDeDatos(falla=True)).get("/api/readyz")
    assert respuesta.status_code == 503
    assert respuesta.headers["content-type"] == "application/health+json"
    assert respuesta.json()["status"] == "fail"
    assert "detalle interno" not in respuesta.text
    assert "detalle interno de D1" in capsys.readouterr().out


def test_readyz_falla_si_el_worker_no_tiene_binding(cliente: TestClient) -> None:
    respuesta = cliente.get("/api/readyz")
    assert respuesta.status_code == 503
    assert respuesta.json()["status"] == "fail"
