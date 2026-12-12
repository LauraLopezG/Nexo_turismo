# Nexo Turismo · Caso 2

Prototipo académico que ayuda a planear un itinerario con base en el destino, los intereses, el presupuesto y el tiempo disponible.

**Estudiante:** Laura Sharis López Gómez · Trabajo individual  
**Repositorio:** [LauraLopezG/Nexo_turismo](https://github.com/LauraLopezG/Nexo_turismo)

## ¿Qué hace la aplicación?

La persona diligencia un formulario y Nexo Turismo:

1. Revisa si la solicitud tiene los datos necesarios y pregunta si falta alguno.
2. Recupera información relevante de las guías cargadas (RAG).
3. Busca lugares asociados con el destino y los intereses.
4. Ordena los lugares candidatos y, cuando es posible, calcula una ruta.
5. Presenta fuentes, estimaciones e información pendiente de verificar.
6. Permite conversar sobre el itinerario y guardarlo con confirmación.

Es un prototipo informativo: no realiza reservas ni pagos. Los horarios, tarifas, disponibilidad, seguridad y tiempos de visita deben confirmarse con las entidades correspondientes.

## Arquitectura

```text
Persona
  ↓ completa preferencias
Frontend React + Vite
  ↓ solicita /api/plan
Backend FastAPI
  ├─ Agente de preferencias: valida y elige consultas
  ├─ RAG: recupera fragmentos de guías propias
  ├─ Nominatim / OpenStreetMap: ubica destino y lugares
  ├─ Agente curador: ordena lugares candidatos
  ├─ OSRM: estima una ruta de conducción
  └─ SQLite: conserva casos, chat y guardados confirmados
  ↓
Itinerario con fuentes y advertencias
```

El frontend envía el formulario a la API mediante `frontend/src/services/api.js`. FastAPI recibe la solicitud en `backend/main.py` y coordina el flujo de agentes en `backend/agentes.py`. El backend valida la salida del curador para que las paradas correspondan con lugares obtenidos de la búsqueda.

## Tecnologías y componentes

| Componente | Uso |
|---|---|
| React 19 y Vite | Formulario, navegación, resultados, chat e historial. |
| Python y FastAPI | API, validaciones y coordinación del flujo. |
| Gemini (opcional) | Interpretación de solicitudes y salida estructurada; puede analizar una imagen adjunta. |
| RAG léxico | Recupera fragmentos por coincidencia de palabras de documentos PDF, TXT o CSV. No usa embeddings ni una base vectorial. |
| OpenStreetMap Nominatim | Geocodificación y búsqueda de lugares. Requiere Internet. |
| OSRM | Estimación de rutas de conducción. Requiere Internet. |
| SQLite | Persistencia local de casos, documentos, mensajes y acciones confirmadas. |

Sin una clave válida de Gemini, la aplicación puede funcionar en modo DEMO con reglas locales. La consulta de mapas y rutas continúa dependiendo de Internet.

### Elección del modelo

El modelo se configura con la variable `GEMINI_MODEL` y la conexión con `GEMINI_API_KEY`. Gemini se integra para interpretar texto y, cuando la persona adjunta una imagen, recibir texto e imagen en la misma solicitud. La API le pide una respuesta estructurada con el esquema JSON del proyecto. Se eligió una variante Flash buscando una respuesta ágil y un costo adecuado para un prototipo académico. La disponibilidad, cuota, latencia y tarifa efectiva dependen del modelo y de la cuenta; deben verificarse antes de una demostración o despliegue. La clave nunca debe guardarse en el repositorio.

## Estructura del proyecto

```text
Nexo-IA-main/
├── backend/
│   ├── main.py          API y endpoints
│   ├── agentes.py       Orquestación y agentes
│   ├── inteligencia.py  Gemini y recuperación RAG
│   ├── herramientas.py  Nominatim, búsqueda de lugares y OSRM
│   ├── almacen.py       Persistencia SQLite
│   ├── models.py        Modelos y validación de datos
│   └── tests/           Pruebas del backend
├── frontend/
│   └── src/
│       ├── App.jsx      Ensamble de vistas y estado general
│       ├── services/api.js  Comunicación con FastAPI
│       └── components/  Formulario, resultado, historial y navegación
├── documentos/
│   └── conectividad.txt Guía local de consulta
├── .env.example         Plantilla sin claves privadas
└── README.md
```

## Requisitos

- Python 3.10 o superior.
- Node.js y npm.
- Internet para Gemini, Nominatim y OSRM.
- Una clave de Gemini para el modo IA; sin ella se puede usar el modo DEMO.

## Instalación y ejecución en Windows

Abre una terminal de PowerShell en la carpeta del proyecto. La primera vez, crea el entorno e instala las dependencias del backend:

```powershell
cd backend
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item ..\.env.example .env
notepad .env
```

En `backend/.env`, agrega tu clave después de `GEMINI_API_KEY=`. Reemplaza también `tu-correo` en `NOMINATIM_USER_AGENT` por un correo de contacto. Guarda el archivo y no compartas ni publiques sus valores.

Inicia el backend en esa terminal y déjala abierta:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

Abre **otra terminal** desde la raíz del proyecto e inicia la interfaz:

```powershell
cd frontend
npm ci
npm run dev
```

Abre en el navegador la dirección que muestre Vite, normalmente `http://127.0.0.1:5173`.

Las dependencias solo se instalan la primera vez para esta copia del proyecto. Para iniciar la aplicación después, abre dos terminales: en `backend`, ejecuta Uvicorn; en `frontend`, ejecuta `npm run dev`.

## Seguridad y privacidad

- La clave de Gemini debe permanecer en `backend/.env`; no la incluyas en capturas, commits ni mensajes.
- El archivo `.gitignore` excluye `.env`, entornos virtuales, `node_modules`, bases SQLite y archivos de compilación.
- No cargues información personal o confidencial en la descripción ni en las guías.
- La ubicación precisa se captura solo si la persona concede permiso al navegador.
- La imagen adjunta puede enviarse a Gemini cuando está configurado el modo IA.

## Pruebas y comandos útiles

**Resultados de la última verificación:** 8 de 8 pruebas unitarias del backend pasaron; la compilación de producción con Vite terminó correctamente; y ESLint terminó sin errores. Las pruebas automatizadas simulan los servicios geográficos, por lo que no demuestran que Nominatim u OSRM estén disponibles en todo momento.

Desde `backend`, ejecuta las pruebas con:

```powershell
.\.venv\Scripts\python.exe -m unittest discover -s tests -v
```

Desde `frontend`, revisa compilación y estilo con:

```powershell
npm run build
npm run lint
```

## Fuentes y atribución

La búsqueda de lugares utiliza OpenStreetMap/Nominatim y el cálculo de rutas utiliza OSRM. Los datos externos pueden estar incompletos o variar. Consulta la [atribución de OpenStreetMap](https://www.openstreetmap.org/copyright).
