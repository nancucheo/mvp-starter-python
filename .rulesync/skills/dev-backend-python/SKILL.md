---
name: dev-backend-python
description: >-
  Cómo escribir el backend (api/): monolito modular, FastAPI asíncrono en Python
  Workers, D1 con repositorio, errores RFC 9457, fechas ISO 8601, reloj inyectado, logs y pruebas.
  Úsala antes de escribir o revisar código Python en api/, por ejemplo al aplicar las tareas de un change
  de OpenSpec. No la uses para el front (dev-frontend-react) ni para decidir arquitectura nueva (eso es una decisión, ADR-ST-001).
targets: ["*"]
---

# dev-backend-python

Reglas para escribir Python en `api/`. Las decisiones están en los ADR citados; esta skill dice cómo
aplicarlas. Si algo de aquí choca con un ADR aceptado, gana el ADR: detente y avisa.

## 1. Antes de escribir: documentación de la versión instalada (Context7)

No uses de memoria la API de una librería. Para FastAPI, Pydantic, Starlette, `workers-py` o Cloudflare:

1. Lee la versión fijada en el lockfile cada vez; no la tomes de memoria ni de esta skill:
   `grep -A1 '^name = "<paquete>"' api/uv.lock`.
2. `resolve-library-id` con `libraryName` (nombre oficial: «FastAPI», «Pydantic», «Cloudflare Workers»)
   y `query` (lo que vas a hacer).
3. `query-docs` con el `libraryId` obtenido, una `query` de un solo tema y `version` = la del lockfile
   (en el parámetro `version`, no como sufijo del ID).
4. Si Context7 no tiene esa versión (le pasa a menudo con FastAPI) o la respuesta no cubre el caso,
   dilo y usa, en este orden:
   1. la skill oficial que trae el paquete (sección 2), que es de la versión exacta;
   2. el código instalado en el contenedor (`docker compose run --rm --no-deps api uv run python -c
      "import inspect, fastapi; print(inspect.getsource(fastapi.routing.APIRouter.get))"`, por ejemplo);
   3. la documentación vigente, avisando que no es la de esa versión.

   Di siempre qué fuente usaste. Para el runtime de Workers, verifica con `pywrangler dev`. No inventes
   funciones ni opciones.

## 2. La skill oficial de FastAPI, con lo que no aplica en Workers

FastAPI trae su propia skill dentro del paquete, de la misma versión que el lockfile. Léela antes del
primer cambio de rutas:

```bash
docker compose run --rm --no-deps api sh -c \
  'cat "$(uv run python -c "import fastapi, os; print(os.path.dirname(fastapi.__file__))")/.agents/skills/fastapi/SKILL.md"'
```

Aplica sus reglas de `Annotated`, modelos de parámetros, tipo de retorno y `response_model`, un handler
por operación, `APIRouter` con prefijo y tags, y `max_body_size`. **No apliques** estas, verificado en el
runtime de Python Workers (ADR-ST-013):

| Dice la skill de FastAPI | En este repo |
|---|---|
| Usa `def` para código bloqueante: corre en un threadpool | No hay hilos: una ruta `def` corre en el hilo principal y bloquea. Siempre `async def` |
| `asyncify` / `syncify` de Asyncer | Necesitan hilos. No se usan |
| `max_concurrency` para no agotar el pool | D1 no tiene pool |
| SQLModel para SQL | D1 se usa por binding, con SQL parametrizado en el repositorio |
| `fastapi dev`, `fastapi run`, FastAPI Cloud, `app.frontend()` | El Worker se levanta con `make up` y se despliega con `deploy.yml`; el front lo sirve el Worker (ADR-ST-007, ADR-ST-008) |
| OpenTelemetry con exportadores | Logs JSON en Workers Logs con `registrar()` (ADR-ST-010) |
| `ty` para tipos | `mypy --strict` (ADR-ST-009) |

## 3. Dónde va cada cosa (ADR-ST-012, ADR-ST-013)

```
api/src/
  principal/            # registra el router de cada módulo; nada de lógica
  plataforma/           # errores, registro, seguridad, reloj, d1, dependencias, salud
  modulos/<modulo>/
    __init__.py         # API pública: el router y lo que otros módulos pueden usar
    dominio/            # entidades, reglas, máquina de estados y el puerto (Protocol). Python puro
    repositorio.py      # implementa el puerto con D1
    servicio.py         # orquesta casos de uso con el puerto; no importa el repositorio
    rutas.py            # HTTP: modelos de entrada y salida, Depends, llama al servicio
```

- Otro módulo se usa solo por su `__init__.py`.
- Lo transversal que necesiten todas las rutas (por ejemplo, la sesión, si el producto la tiene) va como
  dependencia en `plataforma/dependencias.py`, con su alias `*Dep`, junto a `obtener_reloj` y `obtener_db`
  (ADR-ST-012). Dónde viven las reglas de dominio de cada producto (por ejemplo, sus permisos) lo dicen
  sus decisiones y `20-producto.md`, no esta skill.
- import-linter lo verifica en `make lint`. Si un contrato falla, cambia el diseño; no agregues
  `ignore_imports`.
- Un ejemplo completo de las cuatro capas está en [`referencias/modulo-ejemplo.md`](referencias/modulo-ejemplo.md).

## 4. Asincronía y uso de recursos (ADR-ST-013)

- `async def` en toda ruta, dependencia, servicio y repositorio con I/O. Sin `threading`,
  `multiprocessing` ni `asyncio.to_thread`.
- Lanza juntas las operaciones de I/O independientes: `await asyncio.gather(a(), b())`.
- Escrituras que deben ser atómicas (por ejemplo, un registro y su evento de historial): un solo
  `batch()`, y revisa las filas afectadas.
- Nada de N+1: `JOIN` o `IN` en vez de una consulta por fila.
- Mantén bajo el CPU por request (10 ms en el plan gratis, ADR-ST-007): no recorras tablas completas en
  Python si SQL puede agregarlo.
- Obtén D1 con `BaseDeDatosDep` (`plataforma/dependencias.py`); tipa con `plataforma/d1.py`. Los
  resultados son objetos de JavaScript: conviértelos con `to_py()` en el repositorio, nunca más arriba.

## 5. Patrón de diseño por defecto

| Necesidad | Patrón | Dónde |
|---|---|---|
| Reglas y estados | Modelo de dominio con entidades inmutables (`@dataclass(frozen=True)`) y, si hay estados, una máquina de estados explícita (tabla de transiciones) | `dominio/` |
| Permisos | Una función pura que decide si una persona puede hacer una acción sobre un recurso, en un solo lugar | `dominio/` del módulo que el producto decida |
| Guardar y leer | Repositorio que implementa un puerto (`Protocol`) | `repositorio.py` |
| Casos de uso | Capa de servicio: una función o método por caso de uso | `servicio.py` |
| Unidad de trabajo | `batch()` de D1 | `repositorio.py` |
| Historial | Log de eventos append-only, si el producto lo pide | dominio + repositorio |

Si una spec necesita otro patrón, decídelo en el `design.md` del change y explica por qué.

## 6. Firmas, contrato, errores y fechas

- Toda ruta bajo `/api/`; tipo de retorno declarado (modelo de Pydantic). Regenera el contrato con
  `make openapi` y commitéalo (ADR-ST-010).
- Si el esquema público difiere de lo que devuelves, usa `response_model` y deja como anotación de
  retorno el tipo real. Nunca `-> Any` (`mypy --strict`).
- Parámetros con `Annotated[tipo, Path()/Query()/Body()]`; el valor por defecto va como valor de Python,
  nunca dentro del marcador, y un parámetro requerido no lleva `= ...`. Para texto, `pattern=`, no
  `regex=`.
- Dependencias con los alias `*Dep` del repo (`RelojDep`, `BaseDeDatosDep`); un alias nuevo se define
  una vez, en `plataforma/dependencias.py` si es transversal o en el `rutas.py` del módulo si no.
- Errores esperados: `HTTPException` con el código correcto; el manejador lo convierte a RFC 9457. Nunca
  pongas la causa interna en `detail` (ADR-ST-010).
- Fechas: `AwareDatetime`, `date` o `timedelta` en los modelos; Pydantic serializa ISO 8601 en UTC con
  `Z`. No uses `isoformat()` ni `strftime` en respuestas. En D1, `TEXT` ISO 8601 (ADR-ST-014).
- La hora solo viene de `RelojDep`; nunca `datetime.now()` ni `time.time()` (ADR-ST-011).
- Logs: `registrar(nivel, mensaje, **campos)`; solo campos de la lista blanca de `plataforma/registro.py`.
- Sesión y permisos: los define el producto en sus decisiones. Sea cual sea, `/api/livez` y `/api/readyz`
  no exigen sesión (ADR-ST-015).

## 7. Estilo y pruebas

- Máximo 3 argumentos por función, complejidad ≤ 8, sin números mágicos ni código comentado (ruff,
  ADR-ST-009). Nombres en español, como el resto del código.
- `mypy --strict` en todo `src/` salvo `entry.py`.
- Pruebas: el dominio y el servicio con pytest y un repositorio falso que cumple el puerto; las rutas
  con `TestClient`; los permisos en `tests/seguridad/matriz-permisos.yaml`; la aceptación en Gherkin en
  `tests/aceptacion/<capacidad>.feature`, con las etiquetas `@CP-NN`, `@F-NN` y
  `@change-<nombre>` (ADR-ST-011; el hook de OpenSpec la pide antes del código).
- Antes de terminar: `make format`, `make lint`, `make test` y, si cambió una ruta, `make openapi`.

## Fuentes fijadas

| Fuente | Versión |
|---|---|
| Skill oficial de FastAPI (`fastapi/.agents/skills/fastapi/`) | La del `api/uv.lock` |
| Ensayo de hilos, `def` y `gather` en Python Workers | `pywrangler dev`, 2026-12-15 (ADR-ST-013) |
