import csv, hashlib, io, json, math, os, re
from pathlib import Path
from almacen import recuperar_fragmentos, guardar_documento

STOP = {"para","con","una","uno","que","por","las","los","del","desde","hasta","sobre","según","como","quiero","quisiera","plan","viaje","turismo","destino","este","esta","the","and","for","from","with","this"}

def modo_ia(): return bool(os.getenv("GEMINI_API_KEY") and os.getenv("GEMINI_MODEL"))

def generar_json(instruccion, datos, esquema, imagen=None):
    if not modo_ia(): raise RuntimeError("GEMINI_API_KEY/GEMINI_MODEL no configurados")
    from google import genai
    from google.genai import types
    parts=[types.Part.from_text(text=json.dumps(datos,ensure_ascii=False))]
    if imagen: parts.append(types.Part.from_bytes(data=imagen[0],mime_type=imagen[1]))
    cfg=types.GenerateContentConfig(system_instruction=instruccion,response_mime_type="application/json",response_schema=esquema)
    with genai.Client(api_key=os.environ["GEMINI_API_KEY"]) as client:
        response=client.models.generate_content(model=os.environ["GEMINI_MODEL"],contents=parts,config=cfg)
    return esquema.model_validate_json(response.text).model_dump()

def recuperar(consulta, limite=5):
    tokens={t for t in re.findall(r"[\wáéíóúñ]+",consulta.lower()) if len(t)>2 and t not in STOP}
    if not tokens: return []
    scored=[]
    for row in recuperar_fragmentos():
        words=set(re.findall(r"[\wáéíóúñ]+",row["texto"].lower()))
        overlap=len(tokens & words)
        if overlap:
            scored.append({"fuente":row["fuente"],"fragmento":row["texto"],"coincidencias":overlap,"fragmento_id":row["id"]})
    return sorted(scored,key=lambda r:(r["coincidencias"],r["fuente"]),reverse=True)[:limite]

def extraer_texto(nombre, contenido):
    suf=Path(nombre).suffix.lower()
    if suf==".pdf":
        from pypdf import PdfReader
        texto="\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(contenido)).pages)
    elif suf==".csv":
        rows=list(csv.reader(io.StringIO(contenido.decode("utf-8-sig"))))
        texto="\n".join(" | ".join(cell.strip() for cell in row) for row in rows[:500])
    elif suf==".txt": texto=contenido.decode("utf-8-sig")
    else: raise ValueError("Formato no soportado. Usa PDF, TXT o CSV.")
    texto="\n".join(line.strip() for line in texto.splitlines() if line.strip())
    if not texto: raise ValueError("El archivo no contiene texto extraíble.")
    if len(texto)>60000: raise ValueError("El documento supera 60.000 caracteres extraídos.")
    return texto

def indexar_documento(nombre, contenido):
    texto=extraer_texto(nombre,contenido)
    digest=hashlib.sha256(contenido).hexdigest()
    n=guardar_documento(nombre,texto,digest)
    return {"fuente":nombre,"fragmentos":n,"caracteres":len(texto),"metodo":"fragmentos y coincidencia léxica"}


def generar_texto(instruccion, datos):
    if not modo_ia(): raise RuntimeError("GEMINI_API_KEY/GEMINI_MODEL no configurados")
    from google import genai
    from google.genai import types
    parts=[types.Part.from_text(text=json.dumps(datos,ensure_ascii=False))]
    cfg=types.GenerateContentConfig(system_instruction=instruccion,response_mime_type="text/plain")
    with genai.Client(api_key=os.environ["GEMINI_API_KEY"]) as client:
        response=client.models.generate_content(model=os.environ["GEMINI_MODEL"],contents=parts,config=cfg)
    return (response.text or "No hay respuesta disponible.").strip()
