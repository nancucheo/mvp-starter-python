"""Pasos comunes a todas las capacidades (pytest-bdd + Playwright)."""

from playwright.sync_api import APIResponse, Page, expect
from pytest_bdd import given, parsers, then, when

# La primera request a la API tarda mientras Python carga en workerd.
ESPERA_MS = 30_000


@given("que abro la aplicación")
def abrir_aplicacion(page: Page, base_url: str) -> None:
    page.goto(base_url + "/")


@then(parsers.parse('veo "{texto}"'))
def veo_texto(page: Page, texto: str) -> None:
    expect(page.get_by_text(texto)).to_be_visible(timeout=ESPERA_MS)


@when(parsers.parse('consulto "{ruta}"'), target_fixture="respuesta_api")
def consultar(page: Page, base_url: str, ruta: str) -> APIResponse:
    return page.request.get(base_url + ruta, timeout=ESPERA_MS)


@then(parsers.parse('el estado de salud es "{estado}"'))
def estado_de_salud(respuesta_api: APIResponse, estado: str) -> None:
    assert respuesta_api.headers["content-type"] == "application/health+json"
    assert respuesta_api.json()["status"] == estado


@then(parsers.parse('la hora informada es "{hora}"'))
def hora_informada(respuesta_api: APIResponse, hora: str) -> None:
    assert respuesta_api.ok
    assert respuesta_api.json()["checks"]["reloj"][0]["time"] == hora
