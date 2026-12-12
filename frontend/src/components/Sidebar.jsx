export default function Sidebar({mode,view,onPlan,onHistory}){
  const status=mode==='gemini'?'Gemini activo':mode==='demo'?'Modo demostración':mode==='sin conexión'?'API sin conexión':'Conectando…'
  return <aside className="sidebar sidebar-simple">
    <div className="brand"><span className="brand-mark">N</span><div><b>NEXO</b><small>CASO 2 · TURISMO</small></div></div>
    <nav className="simple-nav" aria-label="Navegación principal">
      <button className={`nav-item ${view==='plan'?'active':''}`} onClick={onPlan}>Crear itinerario</button>
      <button className={`nav-item ${view==='history'?'active':''}`} onClick={onHistory}>Historial</button>
    </nav>
    <div className="sidebar-bottom">
      <div className="status-card"><i className={mode==='sin conexión'?'red-dot':'green-dot'}/><div><b>{status}</b><small>FastAPI · SQLite</small></div></div>
      <div className="privacy-mini">La ubicación se comparte solo si das permiso.</div>
    </div>
  </aside>
}
