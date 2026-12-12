# Ejecutar el proyecto en la carpeta de la materia

El proyecto quedará en esta ubicación de tu computador:

```text
C:\Users\laura\OneDrive - uniminuto.edu\Semestre IX\Inteligencia Artificial\Actividad#3\Nexo-IA-Caso2\Nexo-IA-main
```

Como esta copia está en una carpeta nueva, hay que instalar sus dependencias una vez. No necesitas otro computador. Las dependencias de la carpeta anterior no se copian porque pertenecen a esa ubicación. El ZIP no incluye `.env`, ya que contiene la clave privada de Gemini.

## 1. Configurar e iniciar el backend

Abre PowerShell y ejecuta:

```powershell
cd "C:\Users\laura\OneDrive - uniminuto.edu\Semestre IX\Inteligencia Artificial\Actividad#3\Nexo-IA-Caso2\Nexo-IA-main\backend"
py -3 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item ..\.env.example .env
notepad .env
```

En el Bloc de notas, pon tu clave después de `GEMINI_API_KEY=` y deja el modelo disponible en `GEMINI_MODEL`. En `NOMINATIM_USER_AGENT`, reemplaza `tu-correo` por un correo de contacto válido. Guarda el archivo. No compartas `.env` ni lo subas a GitHub. Como el proyecto quedará en OneDrive, ten en cuenta que ese archivo con la clave podría sincronizarse con tu cuenta.

Luego, desde la misma ventana, inicia el servicio:

```powershell
.\.venv\Scripts\python.exe -m uvicorn main:app --reload --port 8000
```

Deja la ventana abierta. Puedes comprobar que responde en `http://127.0.0.1:8000/api/health`. Que indique `gemini` confirma la configuración; genera un itinerario y revisa su traza para confirmar una llamada real a Gemini (`llm_structured`).

## 2. Iniciar la página

Abre una segunda ventana de PowerShell y ejecuta:

```powershell
cd "C:\Users\laura\OneDrive - uniminuto.edu\Semestre IX\Inteligencia Artificial\Actividad#3\Nexo-IA-Caso2\Nexo-IA-main\frontend"
npm ci
npm run dev
```

Deja también abierta esta ventana. Abre en Chrome la dirección que indique Vite; normalmente `http://localhost:5173`.

## 3. Probar el proyecto

1. Pulsa **Probar con Bogotá**.
2. Pulsa **Crear itinerario** y espera la consulta a Gemini y los mapas.
3. Abre la traza para mostrar agentes, herramientas y fuentes.
4. Para mostrar RAG, selecciona un PDF, TXT o CSV (hasta 5 MB) y después pulsa **Indexar fuente**.
5. Para mostrar el chat, pregunta sobre el itinerario.
6. Para mostrar el guardado, pulsa **Confirmar y guardar itinerario** y luego abre **Historial**.

Se requiere Internet para Gemini, Nominatim y OSRM. Si ya habías creado `.venv` o `node_modules` dentro de esta copia, no repitas `py -3 -m venv .venv` ni `npm ci`; abre dos terminales y ejecuta solamente Uvicorn y Vite.

## Cerrar o resolver problemas

- Para detener la aplicación, pulsa `Ctrl+C` en cada ventana.
- Si dice **API sin conexión**, confirma que Uvicorn siga abierto en el puerto 8000.
- Si dice **DEMO**, confirma que guardaste la clave en `backend/.env` y reinicia Uvicorn.
- Si no hay lugares, verifica la conexión a Internet y usa un destino concreto, por ejemplo `Cali, Colombia`.
- **Indexar fuente** se activa después de elegir un archivo PDF, TXT o CSV.
- El botón para guardar aparece solo después de generar un itinerario con al menos una parada.

