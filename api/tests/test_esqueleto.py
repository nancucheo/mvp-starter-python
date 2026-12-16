"""Pruebas de la capa HTTP del esqueleto: contrato, errores RFC 9457, encabezados y logs."""

import json

from fastapi import FastAPI
from fastapi.testclient import TestClient
from pydantic import BaseModel

from principal import crear_app


def test_el_contrato_vive_bajo_api(cliente: TestClient) -> None:
    respuesta = cliente.get("/api/openapi.json")
    assert respuesta.status_code == 200
    assert respuesta.json()["openapi"].startswith("3.1")


def test_ruta_inexistente_responde_problem_details(cliente: TestClient) -> None:
    respuesta = cliente.get("/api/no-existe")
    assert respuesta.status_code == 404
    assert respuesta.headers["content-type"] == "application/problem+json"
    cuerpo = respuesta.json()
    assert cuerpo["type"] == "/problemas/no-encontrado"
    assert cuerpo["instance"].startswith("urn:ocurrencia:")


def test_encabezados_de_seguridad_en_toda_respuesta(cliente: TestClient) -> None:
    for ruta in ("/api/livez", "/api/no-existe"):
        respuesta = cliente.get(ruta)
        assert respuesta.headers["x-content-type-options"] == "nosniff"
        assert respuesta.headers["cross-origin-resource-policy"] == "same-origin"


class _Entrada(BaseModel):
    titulo: str


def _app_con_rutas_de_prueba() -> FastAPI:
    app = crear_app()

    @app.post("/api/prueba/datos")
    async def datos(entrada: _Entrada) -> dict[str, str]:
        return {"titulo": entrada.titulo}

    @app.get("/api/prueba/fallar")
    async def fallar() -> None:
        raise ValueError("secreto que no debe salir")

    return app


def test_datos_invalidos_lista_campos_sin_devolver_valores() -> None:
    cliente = TestClient(_app_con_rutas_de_prueba())
    respuesta = cliente.post("/api/prueba/datos", json={"titulo": 123, "extra": "valor-enviado"})
    assert respuesta.status_code == 422
    cuerpo = respuesta.json()
    assert cuerpo["type"] == "/problemas/datos-invalidos"
    assert cuerpo["errores"][0]["campo"] == "body.titulo"
    assert "valor-enviado" not in respuesta.text


def test_error_interno_sin_causa_y_con_log_otel(capsys) -> None:  # type: ignore[no-untyped-def]
    cliente = TestClient(_app_con_rutas_de_prueba(), raise_server_exceptions=False)
    respuesta = cliente.get("/api/prueba/fallar")
    assert respuesta.status_code == 500
    assert respuesta.json()["type"] == "/problemas/error-interno"
    assert "secreto" not in respuesta.text
    log = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert log["level"] == "error"
    assert log["exception.type"] == "ValueError"
    assert "secreto que no debe salir" in log["exception.message"]
    assert log["ocurrencia.id"] in respuesta.json()["instance"]


def test_metodo_no_permitido_conserva_allow(cliente: TestClient) -> None:
    respuesta = cliente.put("/api/livez")
    assert respuesta.status_code == 405
    assert respuesta.headers["allow"] == "GET"
    assert respuesta.headers["content-type"] == "application/problem+json"
