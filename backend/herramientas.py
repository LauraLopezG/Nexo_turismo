import json, os, threading, time, unicodedata, urllib.parse, urllib.request
from almacen import cache_geo_get, cache_geo_set

_NOMINATIM_LOCK=threading.Lock()
_LAST_NOMINATIM=0.0

def _get_json(url, headers=None, timeout=12):
    request=urllib.request.Request(url,headers=headers or {})
    with urllib.request.urlopen(request,timeout=timeout) as response:
        return json.loads(response.read().decode("utf-8"))

def _nominatim(params):
    global _LAST_NOMINATIM
    base=os.getenv("NOMINATIM_BASE_URL","https://nominatim.openstreetmap.org").rstrip("/")
    clean={k:str(v).strip() for k,v in params.items() if v is not None and str(v).strip()}
    key=base+"?"+urllib.parse.urlencode(clean)
    cached=cache_geo_get(key)
    if cached is not None: return cached
    # Public Nominatim is only called in response to an explicit submitted form; no autocomplete.
    with _NOMINATIM_LOCK:
        delay=1.1-(time.monotonic()-_LAST_NOMINATIM)
        if delay>0: time.sleep(delay)
        ua=os.getenv("NOMINATIM_USER_AGENT","NexoTurismoEducativo/1.0 (prototipo académico)")
        # Count failed calls too, so retries respect the public service's request interval.
        _LAST_NOMINATIM=time.monotonic()
        result=_get_json(key,{"User-Agent":ua,"Accept-Language":"es"})
    cache_geo_set(key,result)
    return result

def geocodificar(texto):
    if not texto.strip(): return None
    results=_nominatim({"q":texto,"format":"jsonv2","limit":1,"addressdetails":0})
    if not results: return None
    r=results[0]
    return {"label":r.get("display_name",texto),"lat":float(r["lat"]),"lon":float(r["lon"]),"bbox":r.get("boundingbox"),"source":"OpenStreetMap Nominatim","osm_type":r.get("osm_type"),"osm_id":r.get("osm_id")}

def _query_for_interest(interest):
    value=interest.strip()
    key=value.lower()
    groups={
      "cultura":"cultural attraction","historia":"historic place","arte":"art museum","museo":"museum","naturaleza":"park garden","gastronomía":"restaurant local food","gastronomia":"restaurant local food","arquitectura":"historic architecture","aventura":"outdoor attraction","compras":"market shopping","religión":"church historic","religion":"church historic"
    }
    for token,term in groups.items():
        if token in key: return term
    return value

def _nominatim_fallback_query(interest):
    normalized=unicodedata.normalize("NFKD",interest.strip().lower()).encode("ascii","ignore").decode("ascii")
    groups={"cultura":"museum","historia":"monument","arte":"art gallery","museo":"museum","naturaleza":"park","gastronomia":"restaurant","arquitectura":"monument","aventura":"attraction","compras":"market","religion":"place of worship"}
    for token,query in groups.items():
        if token in normalized: return query
    return interest.strip()

def _overpass_filters(interest):
    normalized=unicodedata.normalize("NFKD",interest.strip().lower()).encode("ascii","ignore").decode("ascii")
    groups={
      "cultura":[("tourism","museum"),("tourism","attraction"),("amenity","arts_centre")],
      "historia":[("historic",None),("tourism","museum")],
      "arte":[("tourism","gallery"),("tourism","museum"),("amenity","arts_centre")],
      "museo":[("tourism","museum")],
      "naturaleza":[("leisure","park"),("leisure","garden"),("leisure","nature_reserve"),("natural","viewpoint")],
      "gastronomia":[("amenity","restaurant"),("amenity","cafe"),("amenity","food_court")],
      "arquitectura":[("historic",None),("building","heritage")],
      "aventura":[("leisure","sports_centre"),("sport",None),("tourism","attraction")],
      "compras":[("shop",None),("amenity","marketplace")],
      "religion":[("amenity","place_of_worship")]
    }
    for token,filters in groups.items():
        if token in normalized: return filters
    return []

def _buscar_overpass(area, interests, limite_por_interes=4):
    bbox=area.get("bbox") if isinstance(area,dict) else None
    if not bbox or len(bbox)!=4: return [],{"estado":"sin_area"}
    try:
        south,north,west,east=(float(value) for value in bbox)
    except (TypeError,ValueError):
        return [],{"estado":"area_invalida"}
    # Avoid large administrative areas that could overload the public Overpass service.
    if north<=south or east<=west or north-south>2 or east-west>2:
        return [],{"estado":"area_demasiado_amplia"}
    area_query=f"{south},{west},{north},{east}"
    filters=list(dict.fromkeys(item for interest in interests for item in _overpass_filters(interest)))
    if not filters: return [],{"estado":"intereses_sin_etiquetas"}
    selectors=[]
    for key,value in filters:
        tag=f'[{json.dumps(key)}]' if value is None else f'[{json.dumps(key)}={json.dumps(value)}]'
        selectors.append(f'nwr["name"]{tag}({area_query});')
    query="[out:json][timeout:12];("+"".join(selectors)+");out center 30;"
    configured=os.getenv("OVERPASS_BASE_URL","").strip().rstrip("/")
    endpoints=list(dict.fromkeys([configured,"https://overpass.private.coffee/api/interpreter","https://overpass-api.de/api/interpreter"]))
    endpoints=[endpoint for endpoint in endpoints if endpoint]
    payload=None; failures=[]
    for base in endpoints:
        cache_key=base+"?"+urllib.parse.urlencode({"data":query})
        payload=cache_geo_get(cache_key)
        if payload is not None: break
        body=urllib.parse.urlencode({"data":query}).encode("utf-8")
        request=urllib.request.Request(base,data=body,headers={"User-Agent":os.getenv("NOMINATIM_USER_AGENT","NexoTurismoEducativo/1.0 (prototipo académico)"),"Content-Type":"application/x-www-form-urlencoded","Accept":"application/json"})
        try:
            with urllib.request.urlopen(request,timeout=10) as response:
                payload=json.loads(response.read().decode("utf-8"))
            cache_geo_set(cache_key,payload)
            break
        except Exception as exc:
            failures.append({"endpoint":urllib.parse.urlparse(base).netloc,"error":type(exc).__name__})
            payload=None
    if payload is None:
        return [],{"estado":"error","errores":failures}
    places=[]; counts={interest:0 for interest in interests}
    for element in payload.get("elements",[]):
        tags=element.get("tags",{})
        lat=element.get("lat",element.get("center",{}).get("lat"));lon=element.get("lon",element.get("center",{}).get("lon"))
        if lat is None or lon is None: continue
        matched=next((interest for interest in interests if counts[interest]<limite_por_interes and any(key in tags and (value is None or tags.get(key)==value) for key,value in _overpass_filters(interest))),None)
        if not matched: continue
        kind=element.get("type","node");osm_id=element.get("id")
        category=next((f"{key}:{tags[key]}" if tags.get(key) else key for key,value in _overpass_filters(matched) if key in tags and (value is None or tags.get(key)==value)),"lugar")
        places.append({"id":f"{kind}:{osm_id}","name":tags.get("name") or tags.get("official_name") or "Lugar sin nombre","category":category,"address":tags.get("addr:full") or ", ".join(v for v in [tags.get("addr:suburb"),tags.get("addr:city")] if v),"lat":float(lat),"lon":float(lon),"interest":matched,"source":"OpenStreetMap Overpass API","osm_url":f"https://www.openstreetmap.org/{kind}/{osm_id}"})
        counts[matched]+=1
    return places,{"estado":"ok" if places else "sin_resultados","total":len(places),"intereses":counts,"area":"bbox del destino","endpoint":urllib.parse.urlparse(base).netloc}

def buscar_lugares(destino, intereses, limite_por_interes=4, area=None):
    places=[]; seen=set(); traces=[]
    missing_interests=[]
    # A city bounding box keeps the fallback search focused on the requested destination.
    viewbox=None
    bbox=area.get("bbox") if isinstance(area,dict) else None
    if bbox and len(bbox)==4:
        try:
            south,north,west,east=(float(value) for value in bbox)
            viewbox=f"{west},{north},{east},{south}"
        except (TypeError,ValueError):
            viewbox=None
    # Each request is user-triggered, serial, limited, cached, and uses no personal notes/images.
    for interest in list(dict.fromkeys(intereses))[:3]:
        q=f"{_query_for_interest(interest)} {destino}"
        try:
            rows=_nominatim({"q":q,"format":"jsonv2","limit":limite_por_interes,"addressdetails":0,"extratags":1})
            traces.append({"consulta":q,"resultados":len(rows)})
            # Nominatim's free-text search may miss a category + city phrase. Retry the
            # category inside the destination's own bounding box before giving up.
            if not rows and viewbox:
                fallback=_nominatim_fallback_query(interest)
                rows=_nominatim({"q":fallback,"format":"jsonv2","limit":limite_por_interes,"addressdetails":0,"extratags":1,"viewbox":viewbox,"bounded":1,"layer":"poi"})
                traces.append({"consulta":f"{fallback} dentro del área de {destino}","resultados":len(rows),"tipo":"busqueda_acotada"})
            if not rows:
                missing_interests.append(interest)
            for r in rows:
                if not r.get("lat") or not r.get("lon"): continue
                osm_key=f"{r.get('osm_type','place')}:{r.get('osm_id',r.get('place_id'))}"
                if osm_key in seen: continue
                seen.add(osm_key)
                category=r.get("type") or r.get("class") or "lugar"
                places.append({"id":osm_key,"name":r.get("name") or r.get("display_name","Lugar sin nombre").split(",")[0],"category":category,"address":r.get("display_name",""),"lat":float(r["lat"]),"lon":float(r["lon"]),"interest":interest,"source":"OpenStreetMap Nominatim","osm_url":f"https://www.openstreetmap.org/{r.get('osm_type','node')}/{r.get('osm_id','')}"})
        except Exception as exc:
            traces.append({"consulta":q,"error":type(exc).__name__})
            missing_interests.append(interest)
    if missing_interests and area:
        try:
            fallback_places,overpass_trace=_buscar_overpass(area,missing_interests,limite_por_interes)
            traces.append({"herramienta":"buscar_lugares_overpass","consulta":"etiquetas OSM dentro del área del destino",**overpass_trace})
            for place in fallback_places:
                if place["id"] not in seen:
                    seen.add(place["id"]);places.append(place)
        except Exception as exc:
            traces.append({"herramienta":"buscar_lugares_overpass","estado":"error","tipo":type(exc).__name__})
    return places,traces

def calcular_ruta(puntos, perfil="driving"):
    if len(puntos)<2: return {"ok":False,"error":"Se necesitan al menos dos ubicaciones para calcular una ruta."}
    profile=perfil if perfil in {"driving","cycling","walking"} else "driving"
    coords=";".join(f"{p['lon']},{p['lat']}" for p in puntos[:6])
    base=os.getenv("OSRM_BASE_URL","https://router.project-osrm.org").rstrip("/")
    url=f"{base}/route/v1/{profile}/{coords}?overview=false&steps=false"
    try:
        data=_get_json(url,{"User-Agent":os.getenv("NOMINATIM_USER_AGENT","NexoTurismoEducativo/1.0 (prototipo académico)")})
        if data.get("code")!="Ok" or not data.get("routes"): return {"ok":False,"error":data.get("code","Ruta no disponible"),"source":"OSRM"}
        route=data["routes"][0]
        coords_osm=";".join(f"{p['lat']:.6f},{p['lon']:.6f}" for p in puntos[:6])
        map_url="https://www.openstreetmap.org/directions?engine=fossgis_osrm_car&route="+urllib.parse.quote(coords_osm,safe=";,")
        return {"ok":True,"distance_m":round(route["distance"]),"duration_s":round(route["duration"]),"profile":profile,"source":"OSRM","map_url":map_url,"waypoints":route.get("waypoints",[])}
    except Exception as exc:
        return {"ok":False,"error":type(exc).__name__,"source":"OSRM"}
