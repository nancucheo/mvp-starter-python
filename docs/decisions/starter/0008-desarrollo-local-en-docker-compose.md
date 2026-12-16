---
status: Aceptada
date: 2026-12-15
decision-makers: JP
---

# ADR-ST-008 · Todo el desarrollo local corre en Docker Compose y emula el Worker y D1 con `pywrangler dev`

Área: Proceso · Autor: JP (asistido por Claude:claude-opus-5-5) · Origen: [ADR-020 de sd-test](https://github.com/nancucheo/sd-test/blob/a15186d/docs/decisions/0020-desarrollo-local-en-docker-compose.md) · Relacionadas: ADR-ST-004, ADR-ST-007, ADR-ST-011

## Contexto y problema

El repo debe levantarse con una instrucción, y lo que corre en local debe comportarse como lo desplegado.
Los agentes ejecutan comandos del proyecto: si corren directo en la máquina, dependen de lo instalado y
mezclan binarios de macOS y de Linux.

## Opciones consideradas

| Opción | Por qué se descartó |
|---|---|
| Instalar todo en la máquina (Node, uv, Python, wrangler) | Cada máquina queda distinta; los agentes corren código fuera de un entorno controlado |
| FastAPI con `uvicorn` en un contenedor | Corre Python normal y no el de Workers (Pyodide): un paquete incompatible pasa en local y falla al desplegar |
| `wrangler dev --remote` | No está soportado en Python Workers y escribiría en datos reales |
| Dev Container | Obliga a configurar el editor y los agentes dentro del contenedor |

## Resultado de la decisión

En la máquina solo corren Docker, git, el editor y los agentes. Todo lo demás corre con Docker Compose, y
el CI usa el mismo `compose.yaml`.

| Servicio | Qué corre |
|---|---|
| `api` | `pywrangler dev --persist-to /state`: el Worker en `workerd` y D1 con el mismo motor SQLite |
| `migrate` | Migraciones de D1 sobre la base local |
| `web` | Vite con recarga en caliente; su proxy manda `/api` a `api:8787` |
| `app` (perfil `e2e`) | El Worker tal como queda desplegado, con reloj fijo y base propia |
| `e2e` y `zap` (perfil `e2e`) | Pruebas contra `app`, en la red de `app` (`network_mode: "service:app"`): entran por `localhost`, donde el navegador acepta cookies `Secure` por http |

- La base local vive en el volumen `d1-state`; `node_modules` y `.venv` viven dentro de los contenedores.
  `.venv-workers` y `python_modules` quedan en `api/`, ignorados por git, porque `pywrangler` los borra y
  los recrea.
- No se emulan el límite de 10 ms de CPU ni las cuotas diarias: se miden en el despliegue real.
- Atajos en el `Makefile`, los mismos para JP, para los agentes y para el CI (`make help`).

### Consecuencias

- ✅ `make up` es la única instrucción para levantar el proyecto.
- ✅ Lo que pasa en local pasa en el CI.
- ⚠️ Más lento que correr directo, sobre todo la primera vez; la primera request a la API tarda 10–20 s.
- ⚠️ Probado en un Mac Intel (`amd64`); Apple Silicon queda sin probar.
- ⚠️ `web` (Vite) no es idéntico a producción: la aceptación corre contra `app`.

### Reglas para agentes (confirmación)

- No instales dependencias ni ejecutes código del proyecto en la máquina; usa `make` o
  `docker compose run --rm api …`.
- Corre la API con `pywrangler dev`, nunca con `uvicorn`.
- Corre las pruebas de aceptación y E2E contra `app`, no contra `web`.
- Usa la misma ruta `--persist-to /state` en todo comando que toque la D1 local.
- Los secretos locales van en `api/.dev.vars`, ignorado por git; nunca en `compose.yaml` ni en el repo.
- Si agregas un comando de uso frecuente, agrégalo al `Makefile` y úsalo igual en el CI.
