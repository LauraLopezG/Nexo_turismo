# Explicación del proyecto y de los requisitos del PDF

Esta guía explica Nexo Turismo desde lo más básico. Está pensada para leerla antes de la sustentación, aunque no se tengan conocimientos previos de programación o inteligencia artificial.

## 1. El problema que resuelve

Planear un paseo requiere escoger lugares, revisar cuánto tiempo tomaría visitarlos, pensar en el presupuesto y decidir desde dónde comenzar. Esa información puede estar en guías, mapas y páginas distintas.

Nexo Turismo reúne parte de esa información en una aplicación. La persona indica destino, intereses, dinero disponible y tiempo. El programa consulta lugares y rutas y propone un orden de visitas. También puede leer una guía que cargue la persona y responder preguntas posteriores sobre el itinerario.

**La aplicación orienta; no hace reservas ni pagos.** Tampoco puede asegurar que un lugar esté abierto, que una visita sea segura o que los precios estén dentro del presupuesto, porque no consulta tarifas comerciales en tiempo real.

## 2. Palabras importantes, en lenguaje sencillo

| Término | Qué significa en este proyecto |
| --- | --- |
| **Frontend** | La parte que ve y usa la persona: página, botones, campos y resultados. |
| **Backend** | El servicio que recibe esos datos y hace el trabajo: valida, llama al modelo, consulta mapas y guarda resultados. |
| **API** | La puerta de comunicación entre la página y el backend. Por ejemplo, la página envía el formulario a `/api/plan`. |
| **Modelo de IA** | Gemini interpreta texto e imagen y puede producir una respuesta con formato definido. Necesita una clave para conectarse. |
| **Multimodal** | Que el sistema puede recibir más de un tipo de entrada; aquí texto y una imagen opcional. |
| **JSON** | Una forma ordenada de representar datos. Por ejemplo, un destino, una pregunta de aclaración y una lista de herramientas. |
| **Prompt** | Las instrucciones que le explican al modelo su función, qué información usar y qué límites respetar. |
| **RAG** | Recuperación aumentada por generación. Primero busca fragmentos útiles en documentos propios y luego se los entrega al modelo como contexto. |
| **Herramienta** | Una función que permite consultar una fuente o hacer una tarea. Ejemplos: buscar lugares, calcular ruta o leer documentos. |
| **Agente** | Un componente de IA con una responsabilidad específica y capacidad de decidir un paso del flujo. |
| **Orquestador** | El coordinador. Decide qué agente participa, en qué orden y qué herramientas se ejecutan según las decisiones anteriores. |
| **Persistencia** | Guardar información para poder recuperarla después; Nexo usa SQLite, una base de datos guardada en un archivo local. |
| **Trazabilidad** | El registro de qué agentes, herramientas y fuentes participaron en un resultado. No es el razonamiento privado completo del modelo. |

## 3. Partes del programa

```text
Persona que planifica un viaje
             │ llena formulario y recibe respuesta
             ▼
Frontend: React + Vite
             │ envía/consulta datos por la API
             ▼
Backend: FastAPI
   ├── valida la solicitud
   ├── Agente 1: entiende las preferencias y decide consultas
   ├── RAG: recupera fragmentos de guías propias
   ├── Nominatim: busca destinos y lugares
   ├── Agente 2: selecciona y ordena los lugares candidatos
   ├── OSRM: calcula una ruta de conducción cuando responde
   ├── chat: contesta preguntas sobre el caso
   └── SQLite: conserva casos, mensajes, fuentes y acciones
```

### ¿Qué archivos hacen cada trabajo?

| Archivo/carpeta | Explicación sencilla |
| --- | --- |
| `frontend/src/App.jsx` | Mantiene el estado de la página y conecta el formulario, historial, resultados y chat. |
| `frontend/src/components/Sidebar.jsx` | Menú para cambiar entre crear un itinerario e historial; muestra el estado del servicio. |
| `frontend/src/components/Hero.jsx` | Portada sencilla y botón para cargar un ejemplo. |
| `frontend/src/components/ReporteForm.jsx` | Formulario de destino, intereses, presupuesto, horas, punto de inicio, descripción e imagen opcional. |
| `frontend/src/components/ResultadoAnalisis.jsx` | Muestra paradas, fuentes, advertencias, ruta y botón de confirmación para guardar. |
| `frontend/src/components/Capacidades.jsx` | Carga/indexa documentos y presenta el chat asociado al caso. |
| `frontend/src/components/Historial.jsx` | Permite ver y abrir casos anteriores. |
| `frontend/src/services/api.js` | Contiene las llamadas que hace la página a la API del backend. |
| `frontend/src/style.css` | Colores, tamaños, distribución y adaptación a pantallas pequeñas. |
| `backend/main.py` | Define las rutas de la API y coordina la comunicación con agentes y persistencia. |
| `backend/models.py` | Define los campos válidos para viajes, respuestas de agentes, chat y confirmación. |
| `backend/agentes.py` | Define los dos agentes y el orquestador que coordina el flujo. |
| `backend/inteligencia.py` | Conecta Gemini, lee documentos y recupera fragmentos RAG. |
| `backend/herramientas.py` | Consulta Nominatim y OSRM. |
| `backend/almacen.py` | Crea y consulta la base SQLite: casos, documentos, fragmentos, mensajes, acciones y caché geográfica. |
| `backend/requirements.txt` | Lista las librerías de Python que hay que instalar. |
| `backend/tests/test_flujo.py` | Pruebas automatizadas del comportamiento del backend. |
| `documentos/conectividad.txt` | Documento local de orientación turística que el sistema puede recuperar como fuente propia. El nombre se conserva del proyecto base; su contenido corresponde al caso 2. |
| `.env.example` | Plantilla de nombres de configuración. No tiene la clave secreta. |
| `README.md` | Resumen del proyecto, integrantes, tecnología, modelo, fuentes, pruebas y enlaces a las otras guías. |
| `INSTRUCCIONES_EJECUCION_LOCAL.md` | Pasos para iniciar y usar el proyecto en este computador Windows. |
| `EXPLICACION_ESTRUCTURA_Y_PDF.md` | Este documento: explicación detallada de arquitectura y cumplimiento. |
| `SUSTENTACION.md` | Guion y preguntas frecuentes para ensayar la exposición. |

## 4. Qué pasa desde que se escribe el viaje hasta que se guarda

1. **La persona llena el formulario.** Destino, por ejemplo “Cali, Colombia”; intereses, presupuesto máximo, horas y, opcionalmente, punto de inicio, descripción, imagen y ubicación del navegador.
2. **La página manda los datos al backend.** El navegador habla con FastAPI por la API. La imagen viaja como archivo; los demás campos se envían como datos estructurados.
3. **El backend valida.** Revisa que el presupuesto sea un número válido, que las horas estén en el rango aceptado, que haya destino/interés y que las coordenadas estén completas. Si falta algo, devuelve una pregunta para aclararlo.
4. **El primer agente decide.** Identifica intereses y restricciones; decide si debe consultar guías, geocodificar el destino, buscar lugares o calcular una ruta. La aplicación no consulta el mapa cuando todavía necesita aclaración.
5. **El RAG busca en las guías propias.** El programa extrae texto de PDF/TXT/CSV, lo divide en fragmentos y compara palabras con la solicitud. Los fragmentos pertinentes se agregan al contexto del agente que organiza la propuesta y al chat.
6. **Nominatim busca información geográfica.** Recibe consultas de destino e intereses y devuelve candidatos con nombres y coordenadas. Las búsquedas ocurren al enviar el formulario, no en cada tecla. Se limitan, se hacen en serie y se guardan en caché.
7. **El segundo agente ordena candidatos.** Puede considerar intereses, distancia, tiempo y fragmentos recuperados. Debe elegir IDs de lugares que realmente devolvió el mapa; el backend revisa esos IDs antes de usarlos.
8. **OSRM calcula la ruta.** Si hay origen, paradas y respuesta del servicio, calcula distancia y duración aproximada de conducción. Si no responde, la página informa que falta el dato; no inventa una ruta.
9. **La persona revisa el resultado.** La página muestra paradas, fuentes, nota de presupuesto, tiempos estimados e incertidumbres. Los minutos de visita son aproximados y los precios/horarios deben comprobarse con cada entidad.
10. **El guardado requiere confirmación.** Solo al pulsar el botón y confirmar se crea una acción local en SQLite. El caso puede recuperarse desde Historial.
11. **El chat continúa el caso.** Usa el itinerario, los resultados de herramientas, fragmentos de documentos y mensajes recientes. Los mensajes se guardan para recuperarlos después.

## 5. Explicación de los agentes y las decisiones

### Agente 1: agente de preferencias

- **Objetivo:** entender qué quiere hacer el viajero y decidir qué se debe consultar.
- **Entradas:** destino, intereses, presupuesto, horas, punto inicial, descripción e imagen opcional.
- **Decisiones:** pedir aclaración si falta destino/interés/presupuesto/tiempo; detectar algunas contradicciones u objetivos fuera de turismo; escoger herramientas entre `knowledge`, `geocode`, `places` y `route`.
- **Resultado:** un objeto JSON validado con destino normalizado, intereses, pregunta si hace falta aclaración, herramientas elegidas y una razón operativa breve.
- **Herramientas disponibles:** recuperación documental, geocodificación, búsqueda de lugares y rutas.

### Agente 2: agente curador de itinerarios

- **Objetivo:** convertir candidatos existentes en una propuesta ordenada.
- **Entradas:** intereses, presupuesto, horas, candidatos que devolvió Nominatim, fragmentos de guías y origen.
- **Decisiones:** qué candidatos se relacionan con los intereses, cómo ordenarlos y cuántas paradas caben aproximadamente en el tiempo.
- **Resultado:** IDs en orden, resumen, nota del presupuesto e incertidumbres.
- **Regla principal:** no puede inventar lugares. El backend compara sus IDs con la lista real de candidatos y descarta los que no coincidan.

### Orquestador

El orquestador está dentro de `backend/agentes.py`. Coordina a los agentes y decide el orden: primero valida preferencias; si están incompletas, se detiene y pregunta. Si están listas, consulta los documentos y los servicios seleccionados; después invoca al curador si hay lugares; finalmente calcula ruta cuando existen origen y paradas. Registra decisiones y respuestas de herramientas en la traza del caso.

Esto demuestra que los agentes deciden pasos del flujo. No son solo dos prompts independientes: la salida del primero determina qué se ejecuta y la salida del segundo se valida y se usa para construir el resultado.

## 6. Cumplimiento detallado de las siete fases del PDF

### Fase 1. Diseño y arquitectura

**Qué pide:** definir alcance, usuarios y funcionalidades y representar la arquitectura realmente implementada: interfaz, backend, IA, fuentes, herramientas, agentes, orquestador y almacenamiento.

**Cómo se cumple:** el usuario es una persona que planea un recorrido turístico. La descripción, el diagrama de este documento y la tabla de archivos identifican cada parte. Frontend, API, modelo Gemini opcional, guía propia, Nominatim, OSRM, dos agentes, orquestación y SQLite están incluidos.

**Cómo demostrarlo:** abrir la página y señalar el formulario; luego explicar que `App.jsx` llama a FastAPI, y que FastAPI coordina agentes, documentos, mapas y base de datos.

### Fase 2. IA generativa, prompts y análisis multimodal

**Qué pide:** texto e imagen, respuesta estructurada, prompts con rol/contexto/restricciones y aclaraciones ante datos insuficientes, contradictorios o ajenos al caso.

**Cómo se cumple:** el formulario acepta descripción y JPG/PNG/WEBP de hasta 5 MB. Con Gemini configurado, el agente de preferencias recibe campos y foto; los esquemas Pydantic `AgentDecision` y `CuratorDecision` exigen JSON con campos definidos. Los prompts establecen el rol turístico, las herramientas permitidas y reglas como no inventar lugares, tarifas ni horarios. El backend solicita aclaración ante información incompleta; las reglas detectan contradicciones sencillas y algunas solicitudes fuera de turismo, y el prompt de Gemini complementa esa validación.

**Cómo demostrarlo:** enviar una solicitud incompleta para mostrar la pregunta; luego una solicitud completa. Si adjuntas una imagen, explica que es una pista visual y no prueba la ubicación.

**Dependencia importante:** en modo DEMO no se analiza la imagen con Gemini. Para demostrar multimodalidad, verifica la clave y el modo Gemini antes de exponer.

### Fase 3. Datos propios, RAG y geolocalización

**Qué pide:** una fuente propia, carga de documento, recuperación de fragmentos incorporados al contexto, identificación de fuentes y un servicio geográfico externo real.

**Cómo se cumple:** `documentos/conectividad.txt` es una guía local de orientación turística. También se pueden cargar PDF/TXT/CSV de hasta 5 MB. El texto se extrae, se divide en segmentos con solapamiento y se buscan los más relacionados por coincidencia de palabras. Los fragmentos se agregan al contexto del curador y del chat. La respuesta identifica las fuentes. Nominatim consulta destinos/lugares y OSRM consulta rutas reales.

**Qué significa “coincidencia de palabras”:** la versión actual compara palabras compartidas entre pregunta y documento. Es un método RAG sencillo y local; no usa embeddings ni base vectorial, lo cual es válido porque el PDF deja escoger la técnica.

**Cómo demostrarlo:** cargar una guía con texto seleccionable, pulsar Indexar fuente y después solicitar un itinerario o hacer una pregunta relacionada. Abrir la sección de fuentes para mostrar qué documento se recuperó.

### Fase 4. Herramientas y acciones

**Qué pide:** una herramienta para consultar datos/documentos propios, otra para el servicio geográfico y una acción interna real, con confirmación para modificar registros.

**Cómo se cumple:** `recuperar()` busca fragmentos propios; Nominatim geocodifica y busca lugares; OSRM calcula ruta; `confirmar_accion()` escribe el itinerario confirmado en SQLite. La API impide guardarlo si no hay paradas o si faltan aclaraciones.

**Cómo demostrarlo:** generar itinerario, pulsar Confirmar y guardar, aceptar el cuadro de confirmación y abrir Historial. Eso demuestra que la acción ocurrió, no que solo fue descrita.

### Fase 5. Chat contextual y memoria

**Qué pide:** preguntas posteriores al análisis, contexto del caso y herramientas, historial conversacional y respuestas que no inventen datos.

**Cómo se cumple:** el chat se vincula con cada `caso_id`. Incluye la solicitud, el resultado de herramientas, fragmentos pertinentes y los mensajes recientes; `backend/almacen.py` guarda los mensajes en SQLite. El prompt instruye que si no hay evidencia de tarifas, horarios o disponibilidad, debe decirlo.

**Cómo demostrarlo:** después de crear un itinerario, preguntar “¿Qué fuentes usaste?” o “¿Qué tarifas debo confirmar?”. Reabrir el caso del Historial para mostrar que sigue asociado.

### Fase 6. Agentes y orquestación

**Qué pide:** al menos dos agentes con responsabilidades diferentes, entradas, herramientas, decisiones y resultados, coordinados por un mecanismo de orquestación.

**Cómo se cumple:** el agente de preferencias valida y decide herramientas; el curador organiza candidatos reales; el orquestador controla el orden y las condiciones. Las trazas indican qué agente/herramienta intervino y qué resultado resumido tuvo. No se guarda el razonamiento interno del modelo.

**Cómo demostrarlo:** abrir “Agentes, herramientas y fuentes usados” en el resultado y explicar por qué el flujo se detuvo para aclarar, qué búsquedas se ejecutaron y cómo el curador seleccionó lugares devueltos por el servicio.

### Fase 7. Persistencia, trazabilidad y pruebas

**Qué pide:** recuperar casos, análisis, conversaciones y acciones tras reiniciar; registrar agentes/herramientas/fuentes; probar entradas válidas, incompletas/contradictorias, fallos externos, JSON, acciones e historial.

**Cómo se cumple:** SQLite conserva casos y resultados JSON, mensajes, fuentes/documentos y acciones confirmadas. Cada caso contiene una traza resumida. Los helpers abren conexiones nuevas a SQLite para consultas, por eso la información queda en el archivo local después de cerrar el proceso.

Las ocho pruebas cubren: solicitud incompleta, contradicción, solicitud fuera del caso, salida JSON de itinerario válido, error geográfico, acción confirmada, carga/recuperación documental y recuperación de historial/chat. Los servicios geográficos se simulan en las pruebas para que estas no dependan de Internet.

## 7. Modelo, fuentes y decisiones técnicas

- **Gemini Flash:** se usa para interpretar solicitudes, producir JSON y, cuando se adjunta imagen, analizar texto e imagen en una misma llamada. Flash se eligió por priorizar velocidad y eficiencia frente a modelos más grandes. La cuenta debe tener acceso al modelo; costo y cuota pueden variar. Consulta el [catálogo](https://ai.google.dev/gemini-api/docs/models) y los [precios vigentes](https://ai.google.dev/gemini-api/docs/pricing). La variable `GEMINI_MODEL` permite cambiarlo sin editar el código.
- **Modo DEMO:** reglas locales mantienen una demostración básica si no hay clave; no debe presentarse como análisis generativo ni multimodal.
- **OpenStreetMap Nominatim:** consulta nombres/coordenadas y lugares. Se llama al enviar el formulario, no hace autocompletado, limita y guarda en caché solicitudes. El texto personal y la foto no se envían al geocodificador. La ubicación precisa solo se captura si la persona concede permiso al navegador.
- **OSRM:** devuelve una ruta de conducción estimada. No verifica seguridad, accesibilidad, tráfico ni condiciones actuales.
- **RAG léxico:** es fácil de explicar y no requiere servicio adicional, aunque puede perder documentos que expresen la misma idea con otras palabras.
- **SQLite:** simple para una aplicación académica local. Para producción se necesitarían medidas de seguridad, respaldo, monitoreo y una base administrada.

## 8. Límites que conviene explicar con honestidad

1. No hay transacciones comerciales, reservas ni pagos.
2. No se consultan precios de entrada, alimentos o transporte; son “por verificar”. Un presupuesto pequeño puede priorizar lugares públicos, pero no garantiza gratuidad.
3. Los minutos de visita son estimaciones. Horarios, apertura, disponibilidad, accesibilidad y seguridad deben comprobarse con fuentes oficiales.
4. Las consultas reales necesitan Internet y obedecen los límites de Gemini, Nominatim y OSRM.
5. Las pruebas automatizadas simulan mapas y no garantizan que un servicio externo esté disponible durante la sustentación.
6. No cargues información confidencial o datos personales innecesarios. La clave de Gemini solo debe vivir en `backend/.env`, que no se incluye en el ZIP.

## 9. Mini guion para explicarlo en la sustentación

“Nexo Turismo es una aplicación informativa para planificar experiencias según intereses, presupuesto, tiempo y ubicación. La interfaz manda la solicitud a FastAPI. El agente de preferencias revisa que esté completa y decide qué herramientas ejecutar. El sistema recupera fragmentos de una guía propia, consulta lugares en OpenStreetMap y propone un orden con un segundo agente; si hay coordenadas, OSRM calcula la ruta. La respuesta indica fuentes e incertidumbres. Finalmente, el chat conserva el contexto y la persona decide si confirma el guardado en SQLite. No realiza reservas ni inventa tarifas.”

