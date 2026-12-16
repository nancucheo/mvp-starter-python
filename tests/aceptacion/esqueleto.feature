# Prueba de humo del arnés: confirma que el navegador, el Worker y el reloj fijo funcionan juntos.
# Las suites del producto van una por capacidad: tests/aceptacion/<capacidad>.feature (ADR-ST-011).
@esqueleto
Feature: Esqueleto de la aplicación
  La app carga en el navegador y llega a la API, con el reloj fijo del modo e2e.

  Scenario: La pantalla inicial confirma que la API responde
    Given que abro la aplicación
    Then veo "API: ok"

  Scenario: El reloj del modo e2e está fijo
    When consulto "/api/livez"
    Then la hora informada es "2026-12-01T12:00:00Z"

  Scenario: La API está lista para atender, con D1 respondiendo
    When consulto "/api/readyz"
    Then el estado de salud es "pass"
