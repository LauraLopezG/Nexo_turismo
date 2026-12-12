# Nexo Turismo — Caso 2

## Ficha del proyecto

- **Caso:** turismo y planificación de experiencias.
- **Integrante:** Laura Sharis López Gómez. Trabajo individual.
- **Objetivo:** ayudar a una persona a organizar un itinerario según destino, intereses, presupuesto, tiempo y punto de inicio.
- **Tipo de solución:** prototipo académico informativo. No cobra, compra ni reserva; tampoco garantiza tarifas, horarios o disponibilidad.
- **Repositorio de GitHub:** pendiente de publicar. Al crear el repositorio, reemplaza esta línea por su enlace y entrégalo en la plataforma.

## ¿Qué hace?

La aplicación recibe las preferencias del viajero, revisa si falta información, consulta lugares y rutas, y propone un recorrido con fuentes y advertencias. También permite cargar una guía propia, preguntar por el itinerario en un chat y guardar el resultado después de confirmarlo.

La interfaz es React y el servicio que coordina los datos es FastAPI. En el backend participan dos agentes: uno revisa la solicitud y decide qué consultar; otro ordena los lugares que devolvió el mapa. SQLite guarda los casos, documentos, mensajes y acciones confirmadas.

## Agentes, herramientas y fuentes

- **Agente de preferencias:** valida los datos del viaje, pide aclaraciones y decide si necesita documentos, geocodificación, búsqueda de lugares o ruta.
- **Agente curador:** ordena candidatos reales según intereses, tiempo y cercanía; el backend valida sus identificadores.
- **Herramientas:** RAG para guías propias, Nominatim para lugares/coordenadas, OSRM para rutas y una acción confirmable para guardar en SQLite.
- **Fuentes:** `documentos/conectividad.txt`, documentos PDF/TXT/CSV que cargue la persona, OpenStreetMap/Nominatim y OSRM. La disponibilidad externa requiere Internet.

## Tecnologías y modelo

- **Interfaz:** React 19, Vite y CSS.
- **API y reglas:** Python, FastAPI, Pydantic y Uvicorn.
- **Modelo de IA:** Gemini Flash mediante `google-genai`. Se eligió por su entrada de texto e imagen y sus respuestas estructuradas, con enfoque Flash en rapidez y eficiencia de costo. La clave, cuotas, disponibilidad, latencia y precio dependen de la cuenta y del servicio. Revisa el [catálogo oficial de modelos](https://ai.google.dev/gemini-api/docs/models) y los [precios vigentes](https://ai.google.dev/gemini-api/docs/pricing).
- **Documentos propios/RAG:** guía local `documentos/conectividad.txt` y carga de PDF, TXT o CSV. Los fragmentos se buscan por coincidencia de palabras.
- **Geografía:** OpenStreetMap Nominatim busca y ubica destinos y lugares; OSRM calcula una ruta de conducción. Ambos requieren Internet. Atribución: [© OpenStreetMap contributors](https://www.openstreetmap.org/copyright).
- **Persistencia:** SQLite, en un archivo local creado en `backend` al ejecutar la aplicación.

Sin clave de Gemini se puede usar el modo DEMO, que aplica reglas locales; la interpretación con IA y el análisis de imágenes requieren clave válida. Los servicios de mapas siguen dependiendo de Internet.

## Arquitectura

```text
Persona → Interfaz React → API FastAPI → Agente de preferencias
                                      ├→ RAG de documentos propios
                                      ├→ Nominatim: lugares y coordenadas
                                      ├→ Agente curador: orden de visitas
                                      ├→ OSRM: ruta y distancia
                                      └→ SQLite: historial, chat y guardado confirmado
```

La [explicación de la estructura y las siete fases del PDF](docs/EXPLICACION_ESTRUCTURA_Y_PDF.md) desarrolla este flujo paso a paso y define los términos técnicos en lenguaje sencillo.

## Organización de carpetas

```text
Nexo-IA-main/
├── README.md                 resumen principal del proyecto
├── .env.example              plantilla de configuración sin claves
├── backend/                  API, agentes, RAG, mapas y pruebas
├── frontend/                 interfaz React
├── documentos/               guía turística local
└── docs/                     instrucciones y documentos de apoyo
    ├── INSTRUCCIONES_EJECUCION_LOCAL.md
    ├── EXPLICACION_ESTRUCTURA_Y_PDF.md
    └── SUSTENTACION.md
```

Las [instrucciones para usarlo en este computador](docs/INSTRUCCIONES_EJECUCION_LOCAL.md) y el [guion de sustentación](docs/SUSTENTACION.md) están agrupados en `docs/` para mantener la raíz del código más despejada.

## Instalación y ejecución

La copia organizada para la materia debe instalar sus dependencias una vez porque está en una carpeta distinta. Sigue las [instrucciones de ejecución local](docs/INSTRUCCIONES_EJECUCION_LOCAL.md). Se necesita Internet para Gemini y los mapas.

Resumen: en una terminal inicia el backend desde `backend` con `uvicorn main:app --reload --port 8000`; en otra, desde `frontend`, ejecuta `npm ci` y `npm run dev`. Luego abre `http://localhost:5173`.

## Pruebas realizadas

- Ocho pruebas del backend: entrada incompleta, contradicción, solicitud fuera del caso, itinerario válido, servicio geográfico fallido, guardado confirmado, indexación/recuperación de guía y recuperación de historial/chat.
- `npm run build`: correcto.
- `npm run lint`: correcto.

Para repetirlas con las dependencias instaladas: desde `backend`, ejecuta `.\.venv\Scripts\python.exe -m unittest discover -s tests -v`; desde `frontend`, ejecuta `npm run build` y `npm run lint`.

Las pruebas unitarias simulan los mapas; para una demostración en vivo se necesita Internet. Para ver el paso a paso de la sustentación, consulta [SUSTENTACION.md](docs/SUSTENTACION.md).

## Archivos de configuración

El archivo `.env.example` incluye los nombres de las variables necesarias y no contiene claves reales. Crea `backend/.env` en cada computador y añade allí tu propia clave; no publiques `.env` en GitHub.

