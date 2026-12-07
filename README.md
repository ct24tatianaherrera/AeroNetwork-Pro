# AeroNetwork Pro 2.0
Proyecto independiente de portafolio de Elsy Herrera. Datos sintéticos, no afiliado a Copa Airlines.

## Inicio en Windows
1. Instalar Python 3.10 o superior desde python.org (activar Add Python to PATH).
2. Descomprimir el ZIP, abrir la carpeta AeroNetwork-Pro y ejecutar `Iniciar.bat`.
3. Abrir http://127.0.0.1:8000/ en el navegador. Mantener abierta la consola.

Alternativa multiplataforma:
```
python -m venv .venv
# activar entorno virtual según sistema
pip install -r requirements.txt
python -m uvicorn app.main:app --host 127.0.0.1 --port 8000
```
La base SQLite se genera automáticamente. API interactiva: http://127.0.0.1:8000/docs. Exportación CSV compatible con Power BI. No requiere Node ni claves API.

## Arquitectura
- Frontend modular: HTML semántico, CSS responsive, JavaScript ES modules, fetch, SVG.
- Backend: Python, FastAPI, Pydantic, JSON REST.
- Persistencia: SQLite, SQL parametrizado, escenarios guardados.
- Motor: simulación de capacidad, tarifa, demanda y costos; programación dinámica con restricciones simultáneas de vuelos y horas.
- Pruebas: `python -m unittest discover -s tests -v`.

## Endpoints
GET /api/dashboard?month=12&region=Todas; GET /api/export; POST /api/simulate; POST /api/optimize; GET/POST /api/scenarios; DELETE /api/scenarios/{id}.

## Alcance y limitaciones
12 rutas, 144 registros ficticios. La demanda es potencial y se limita por capacidad. Los meses son semanas representativas, no totales mensuales. Las horas de bloque son aproximaciones de ida, redondeadas hacia arriba a media hora. La optimización maximiza contribución incremental con un límite de frecuencias y horas, sin restricciones reales de red, slots, tripulación o flota. Contribución no es utilidad neta. Sin autenticación: ejecutar localmente, no exponer públicamente sin protección y aislamiento de datos. No consume APIs externas; ofrece una API propia. Sin archivo PBIX. GitHub Pages solo aloja archivos estáticos y no puede ejecutar Python; para publicar la aplicación completa usar un servicio compatible con ASGI y almacenamiento persistente. No incluye mapa de rutas de la versión previa; queda pendiente de reincorporar.
