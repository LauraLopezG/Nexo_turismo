import json, os, sqlite3
from pathlib import Path
DB=Path(os.getenv("NEXO_DB_PATH",Path(__file__).with_name("nexo_turismo.sqlite3")))
GUIDE_PATH=Path(__file__).resolve().parent.parent/"documentos"/"conectividad.txt"
BASE_GUIDE=GUIDE_PATH.read_text(encoding="utf-8") if GUIDE_PATH.exists() else "Guía base Nexo Turismo: no inventes tarifas ni horarios; cita fuentes recuperadas y distingue datos geográficos de estimaciones de visita."

def conectar():
    DB.parent.mkdir(parents=True,exist_ok=True)
    c=sqlite3.connect(DB,timeout=15);c.row_factory=sqlite3.Row;c.execute("PRAGMA foreign_keys=ON")
    return c

def guardar_documento_en(c,fuente,texto,sha256):
    old=c.execute("SELECT id FROM documentos WHERE fuente=?",(fuente,)).fetchone()
    if old:
        doc_id=old["id"];c.execute("DELETE FROM fragmentos WHERE documento_id=?",(doc_id,));c.execute("UPDATE documentos SET sha256=?,creado=CURRENT_TIMESTAMP WHERE id=?",(sha256,doc_id))
    else:
        c.execute("INSERT INTO documentos(fuente,sha256) VALUES (?,?)",(fuente,sha256));doc_id=c.execute("SELECT id FROM documentos WHERE fuente=?",(fuente,)).fetchone()["id"]
    parts=[texto[i:i+1000] for i in range(0,len(texto),850)]
    c.executemany("INSERT INTO fragmentos(documento_id,fuente,texto) VALUES (?,?,?)",[(doc_id,fuente,part) for part in parts if part.strip()])
    return len(parts)

def iniciar():
    with conectar() as c:
        c.executescript("""
        CREATE TABLE IF NOT EXISTS casos(id INTEGER PRIMARY KEY,creado TEXT DEFAULT CURRENT_TIMESTAMP,solicitud TEXT NOT NULL,resultado TEXT NOT NULL,estado TEXT NOT NULL DEFAULT 'analizado');
        CREATE TABLE IF NOT EXISTS documentos(id INTEGER PRIMARY KEY,fuente TEXT UNIQUE NOT NULL,sha256 TEXT NOT NULL,creado TEXT DEFAULT CURRENT_TIMESTAMP);
        CREATE TABLE IF NOT EXISTS fragmentos(id INTEGER PRIMARY KEY,documento_id INTEGER NOT NULL,fuente TEXT NOT NULL,texto TEXT NOT NULL,FOREIGN KEY(documento_id) REFERENCES documentos(id) ON DELETE CASCADE);
        CREATE TABLE IF NOT EXISTS mensajes(id INTEGER PRIMARY KEY,caso_id INTEGER NOT NULL,rol TEXT NOT NULL,texto TEXT NOT NULL,creado TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(caso_id) REFERENCES casos(id));
        CREATE TABLE IF NOT EXISTS acciones(id INTEGER PRIMARY KEY,caso_id INTEGER NOT NULL UNIQUE,tipo TEXT NOT NULL,resultado TEXT NOT NULL,confirmada TEXT DEFAULT CURRENT_TIMESTAMP,FOREIGN KEY(caso_id) REFERENCES casos(id));
        CREATE TABLE IF NOT EXISTS geo_cache(clave TEXT PRIMARY KEY,respuesta TEXT NOT NULL,creado TEXT DEFAULT CURRENT_TIMESTAMP);
        """)
        if not c.execute("SELECT 1 FROM documentos WHERE fuente=?",("conectividad.txt",)).fetchone():
            import hashlib
            guardar_documento_en(c,"conectividad.txt",BASE_GUIDE,hashlib.sha256(BASE_GUIDE.encode()).hexdigest())

def guardar_documento(fuente,texto,sha256):
    with conectar() as c:return guardar_documento_en(c,fuente,texto,sha256)

def guardar_caso(solicitud,resultado):
    with conectar() as c:
        cur=c.execute("INSERT INTO casos(solicitud,resultado,estado) VALUES (?,?,?)",(json.dumps(solicitud,ensure_ascii=False),json.dumps(resultado,ensure_ascii=False),"aclaracion" if resultado.get("analysis",{}).get("needs_clarification") else "analizado"))
        return cur.lastrowid

def obtener_caso(caso_id):
    with conectar() as c:
        row=c.execute("SELECT * FROM casos WHERE id=?",(caso_id,)).fetchone();action=c.execute("SELECT id,tipo,resultado,confirmada FROM acciones WHERE caso_id=?",(caso_id,)).fetchone()
    if not row:return None
    return {"id":row["id"],"creado":row["creado"],"solicitud":json.loads(row["solicitud"]),"resultado":json.loads(row["resultado"]),"estado":row["estado"],"action":dict(action) if action else None}

def listar_casos():
    with conectar() as c:rows=list(c.execute("SELECT id,creado,solicitud,resultado,estado FROM casos ORDER BY id DESC LIMIT 100"))
    out=[]
    for r in rows:
        request=json.loads(r["solicitud"]);result=json.loads(r["resultado"])
        out.append({"id":r["id"],"creado":r["creado"],"destino":request.get("destination",""),"intereses":request.get("interests",[]),"titulo":result.get("analysis",{}).get("title","Plan de viaje"),"estado":r["estado"]})
    return out

def confirmar_accion(caso_id,resultado):
    with conectar() as c:
        c.execute("INSERT OR IGNORE INTO acciones(caso_id,tipo,resultado) VALUES (?,?,?)",(caso_id,"guardar_itinerario",json.dumps(resultado,ensure_ascii=False)))
        row=c.execute("SELECT id,caso_id,tipo,resultado,confirmada FROM acciones WHERE caso_id=?",(caso_id,)).fetchone();c.execute("UPDATE casos SET estado='itinerario_guardado' WHERE id=?",(caso_id,))
    return dict(row)

def guardar_mensaje(caso_id,rol,texto):
    with conectar() as c:c.execute("INSERT INTO mensajes(caso_id,rol,texto) VALUES (?,?,?)",(caso_id,rol,texto))

def obtener_mensajes(caso_id,limite=20):
    with conectar() as c:rows=list(c.execute("SELECT rol,texto,creado FROM mensajes WHERE caso_id=? ORDER BY id DESC LIMIT ?",(caso_id,limite)))
    return [dict(r) for r in rows[::-1]]

def recuperar_fragmentos():
    with conectar() as c:return [dict(r) for r in c.execute("SELECT id,fuente,texto FROM fragmentos")]

def cache_geo_get(clave):
    with conectar() as c:row=c.execute("SELECT respuesta FROM geo_cache WHERE clave=?",(clave,)).fetchone()
    return json.loads(row["respuesta"]) if row else None

def cache_geo_set(clave,respuesta):
    with conectar() as c:c.execute("INSERT OR REPLACE INTO geo_cache(clave,respuesta) VALUES (?,?)",(clave,json.dumps(respuesta,ensure_ascii=False)))

iniciar()

