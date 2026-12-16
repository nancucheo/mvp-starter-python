"""Punto de entrada del Worker (Python Workers): pasa cada request a la app FastAPI."""

from workers import WorkerEntrypoint

from principal import crear_app

app = crear_app()


class Default(WorkerEntrypoint):
    async def fetch(self, request):  # type: ignore[no-untyped-def]
        import asgi

        return await asgi.fetch(app, request.js_object, self.env)
