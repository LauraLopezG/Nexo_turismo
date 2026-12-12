# Guion para sustentar — Nexo Turismo, caso 2

## Presentación breve

“Nexo Turismo es un prototipo de asistente para construir itinerarios turísticos personalizados. El caso plantea que una persona necesita recomendaciones según sus intereses, presupuesto, tiempo y ubicación. La solución combina una interfaz web, un backend con dos agentes especializados, recuperación de información de guías propias, herramientas geográficas y persistencia local. El sistema muestra de dónde obtiene los lugares y aclara qué datos siguen pendientes de verificar.”

## Problema y objetivo

El problema es que planear un recorrido implica reunir información dispersa y contrastarla con restricciones personales. Una recomendación automática puede ser poco confiable si inventa precios, no considera el tiempo o no explica la fuente. El objetivo del prototipo es ordenar esa información y asistir la decisión del viajero, no reemplazar la confirmación con los establecimientos ni realizar reservas.

## Recorrido para la demostración

1. **Mostrar la pantalla inicial.** Explicar los datos de entrada: ciudad, intereses, presupuesto máximo en COP, duración, punto de inicio y preferencias. La imagen y la ubicación son opcionales.
2. **Probar una solicitud incompleta.** Dejar un campo obligatorio sin diligenciar. El primer agente identifica lo que falta y pregunta antes de consultar lugares. Así se muestra la validación y no una respuesta inventada.
3. **Probar una solicitud completa.** Usar, por ejemplo, Bogotá, cultura/historia/naturaleza, $150.000 COP y cinco horas. Explicar que ese ejemplo es una entrada para la demostración, no un precio real del recorrido.
4. **Explicar el flujo.** El backend recupera fragmentos de documentos cargados; consulta Nominatim para lugares; el curador ordena candidatos; OSRM calcula una ruta cuando está disponible. La interfaz presenta el resultado, fuentes, incertidumbres y advertencias.
5. **Abrir “Agentes, herramientas y fuentes usados”.** Mostrar la traza legible que permite saber qué herramienta fue llamada y si respondió. No se guarda el razonamiento interno del modelo.
6. **Demostrar fuentes propias.** Cargar un PDF/TXT/CSV de guía turística y explicar que el texto se extrae, divide en fragmentos y se recupera por coincidencia de palabras para responder al contexto del destino.
7. **Demostrar conversación.** Preguntar por tarifas o fuentes. El chat utiliza el itinerario, los mensajes recientes y fragmentos recuperados; si no hay evidencia de tarifas, responde que deben confirmarse.
8. **Guardar con consentimiento.** Pulsar “Confirmar y guardar itinerario”. La API valida que haya paradas y persiste una acción local en SQLite. Sin confirmación, esa acción no se ejecuta.
9. **Mostrar historial.** Explicar que la persona puede recuperar casos ya analizados y sus conversaciones.

## Arquitectura explicada con claridad

- **Frontend React/Vite:** recoge datos y comunica el resultado de forma comprensible. No decide qué lugares existen.
- **FastAPI:** valida los datos, ofrece endpoints y coordina los componentes.
- **Agente 1, preferencias:** interpreta la solicitud, detecta faltantes o posibles contradicciones y decide qué herramientas necesita el flujo.
- **RAG documental:** indexa texto extraído de archivos PDF, TXT o CSV. La recuperación actual es léxica; no se debe describir como búsqueda vectorial.
- **Herramienta Nominatim:** busca el destino y candidatos de interés usando OpenStreetMap. Las llamadas se hacen al enviar el formulario, con límite, caché y atribución.
- **Agente 2, curador:** prioriza y ordena los lugares devueltos por el servicio. Si se usa Gemini, la respuesta estructurada se verifica contra IDs reales antes de mostrarla.
- **Herramienta OSRM:** calcula una ruta de conducción y una duración aproximada. Si falla, se indica que no está disponible.
- **SQLite:** mantiene casos, documentos, fragmentos, mensajes, caché geográfica y acciones confirmadas.
- **Gemini opcional:** produce análisis estructurado y puede considerar la imagen adjunta; las instrucciones del prompt señalan que esa imagen es solo una pista y no una verificación geográfica.

## Cómo se atienden los siete aspectos del caso

1. **Alcance y arquitectura:** cliente web, API, agentes, servicios, documentos y base local están separados y documentados.
2. **Entrada multimodal/JSON:** campos estructurados y foto opcional; se verifican solicitudes incompletas, contradictorias y ajenas al dominio.
3. **Documentos y RAG:** admite guías propias en PDF/TXT/CSV, extrae el texto y recupera fragmentos relevantes.
4. **Herramientas y acción confirmada:** integra datos geográficos/rutas y exige confirmación para guardar el itinerario.
5. **Chat con contexto:** conserva mensajes por caso y usa el viaje y fragmentos consultados.
6. **Agentes especializados:** uno valida/decide herramientas y otro cura/ordena candidatos; el backend orquesta.
7. **Persistencia, auditoría y validación:** SQLite conserva el registro y una traza resumida; las pruebas simulan casos exitosos y fallos.

## Preguntas probables y respuestas

**¿Por qué usar dos agentes?**  
Separamos responsabilidades: uno aclara la solicitud y escoge herramientas; el otro trabaja únicamente con candidatos reales y arma el orden. Es más fácil revisar y probar cada paso.

**¿Cómo evita inventar lugares?**  
El curador recibe los candidatos devueltos por Nominatim. Antes de armar las paradas, el backend descarta cualquier identificador que no pertenezca a esa lista.

**¿Cómo sabe que el plan cabe en el presupuesto?**  
No lo asegura si faltan tarifas. El presupuesto es un límite que declara el usuario; la solución muestra que entradas y consumos deben confirmarse. La priorización de espacios públicos es una heurística, no una garantía de gratuidad.

**¿Qué significa RAG aquí?**  
Se extraen documentos propios, se dividen en fragmentos y se recuperan los que comparten términos con la consulta. Es una versión sencilla, transparente y local; aún no usa embeddings ni una base vectorial.

**¿Qué pasa si Gemini o el mapa no están disponibles?**  
Sin la clave de Gemini el modo DEMO realiza validación y ranking con reglas. Si el mapa o la ruta fallan, el caso conserva la limitación y no presenta una respuesta externa como si se hubiera obtenido.

**¿La ruta garantiza que sea seguro o que se pueda caminar?**  
No. Esta versión usa OSRM con perfil de conducción y entrega una estimación de ruta/tiempo. No verifica seguridad, accesibilidad, cierres o tráfico actual.

**¿Qué datos personales se envían?**  
El usuario decide si comparte ubicación. Nominatim recibe búsquedas de destino/interés y opcionalmente punto de inicio; no recibe la descripción personal ni la fotografía. La imagen puede enviarse a Gemini al habilitarlo, así que no deben incluirse datos sensibles.

**¿Qué mejoraría en una siguiente fase?**  
Validar tarifas y horarios con fuentes oficiales o API autorizada; agregar perfiles de movilidad, transporte público, mapa visual, evaluación con usuarios y monitoreo de calidad. También se podría reemplazar la recuperación léxica por un índice semántico si el volumen documental lo justifica.

## Limitaciones que conviene decir en voz alta

“La solución es un prototipo académico, no un servicio de reservas. Los datos de mapas dependen de servicios externos; el modelo Gemini requiere una clave; los tiempos de visita son aproximados; y no hay una integración confiable de tarifas. El valor principal es el flujo trazable: pregunta lo necesario, consulta fuentes, restringe al agente a candidatos observables y deja que el usuario confirme el guardado.”

