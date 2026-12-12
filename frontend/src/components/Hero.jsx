export default function Hero({onExample}){
  return <section className="hero hero-simple">
    <div className="hero-copy">
      <div className="eyebrow"><i className="eyebrow-dot"/> CASO 2 · TURISMO</div>
      <h1>Planea tu próxima experiencia.</h1>
      <p>Arma un itinerario según tus intereses, presupuesto, tiempo y ubicación.</p>
      <button className="hero-example" type="button" onClick={onExample}>Probar con Bogotá <span>→</span></button>
    </div>
  </section>
}
