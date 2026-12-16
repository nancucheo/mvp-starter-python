---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-013 · El código es asíncrono de punta a punta y cada módulo accede a D1 con un repositorio que implementa un puerto del dominio

Área: Arquitectura · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-027 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0027-asincronia-y-acceso-a-datos-con-repositorio.md) · Relacionadas: ADR-ST-007, ADR-ST-012, ADR-ST-016

## Contexto y problema

En Python Workers, «usar bien los recursos» no se traduce como en un servidor tradicional: el runtime es
Pyodide dentro de un isolate de V8, y D1 se usa por un binding. Falta fijar el modelo de concurrencia y el
patrón de acceso a datos de cada módulo. Verificado con `pywrangler dev` en `sd-test` (2026-12-15).

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Hilos o procesos | No funcionan en Python Workers: `threading.Thread` falló con `can't start new thread` |
| Rutas `def` (síncronas) | Corren en el hilo principal: no hay threadpool y bloquean el event loop |
| Pool de conexiones propio | D1 no tiene conexiones: cada consulta es una llamada por el binding |
| SQL directo en el servicio | Mezcla reglas y persistencia; el servicio no se prueba sin D1 |
| Decidir el patrón en cada change | Módulos con patrones distintos; las skills y el revisor no tendrían un criterio común |

## Resultado de la decisión

**Backend:**

- Toda ruta, dependencia, servicio y repositorio que haga I/O es `async def` y usa `await`.
- Las operaciones de I/O independientes se lanzan juntas con `asyncio.gather` (en el ensayo, 5 lecturas a
  D1: ~18 ms juntas frente a 30–50 ms en serie, en local).
- El paralelismo entre requests lo da Cloudflare con más isolates.

```
modulos/<modulo>/
  dominio/        # entidades, reglas y el puerto: un Protocol con lo que el negocio necesita
  repositorio.py  # implementa el puerto con env.DB: SQL, batch() y lecturas con gather
  servicio.py     # valida con el dominio y llama al puerto; no conoce D1
  rutas.py        # HTTP: obtiene D1 con Depends(obtener_db), arma el repositorio y llama al servicio
```

- **Unidad de trabajo = `batch()`:** D1 corre las sentencias en orden en una transacción; si una falla, no
  aplica ninguna.
- Sin N+1: una consulta con `JOIN` o `IN`, no una por fila.
- La Sessions API de D1 (réplicas de lectura, en beta) no se usa.

**Front:** las requests independientes se lanzan juntas (ADR-ST-016); el trabajo de CPU de más de 50 ms
seguidos va a un Web Worker.

### Consecuencias

- ✅ El dominio y el servicio se prueban sin D1, con un repositorio falso.
- ✅ Cambiar de base queda acotado al repositorio.
- ⚠️ Más archivos por módulo.
- ⚠️ Pasar una lista de sentencias de Python a `batch()` puede necesitar conversión a JavaScript
  (`to_js`): se verifica con `pywrangler dev` en el primer change que escriba datos.

### Reglas para agentes (confirmación)

- Escribe `async def` en todo lo que haga I/O; no escribas rutas `def`.
- No uses `threading`, `multiprocessing` ni `asyncio.to_thread`.
- Lanza con `asyncio.gather` las operaciones de I/O que no dependen entre sí.
- Define el puerto como `Protocol` en `dominio/`, impleméntalo en `repositorio.py` y no importes el
  repositorio desde el servicio.
- Escribe juntos en un `batch()` los cambios que deben ser atómicos y revisa las filas afectadas.
- Obtén D1 solo con `Depends(obtener_db)`; no leas `request.scope["env"]` en las rutas.
