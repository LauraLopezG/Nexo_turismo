import { useEffect, useState } from 'react';
import Sidebar from './components/Sidebar';
import Header from './components/Header';
import Hero from './components/Hero';
import ReporteForm from './components/ReporteForm';
import ResultadoAnalisis from './components/ResultadoAnalisis';
import History from './components/Historial';
import { Documentos, PlanChat } from './components/Capacidades';
import Footer from './components/Footer';
import { consultarEstado, planificar, consultarCasos, consultarCaso } from './services/api';

const initial={destination:'',interests:[],budget:'',hours:'',startingPoint:'',description:'',coordinates:null,image:null};
export default function App(){
 const [form,setForm]=useState(initial),[result,setResult]=useState(null),[mode,setMode]=useState('conectando'),[view,setView]=useState('plan');
 const [loading,setLoading]=useState(false),[error,setError]=useState(''),[history,setHistory]=useState([]),[historyLoading,setHistoryLoading]=useState(false),[historyError,setHistoryError]=useState('');
 useEffect(()=>{let active=true;const check=()=>consultarEstado().then(d=>{if(active)setMode(d.ai_mode)}).catch(()=>{if(active)setMode('sin conexión')});check();const timer=window.setInterval(check,8000);return()=>{active=false;window.clearInterval(timer)}},[]);
 function update(field,value){setForm(current=>({...current,[field]:value}))}
 async function submit(e){e.preventDefault();setLoading(true);setError('');try{const interests=[...form.interests];const custom=form.customInterest?.trim();if(custom&&!interests.includes(custom)&&interests.length<5)interests.push(custom);const data=await planificar({...form,interests});setResult(data);setMode(data.mode);setView('plan')}catch(err){setError(err.message||'No fue posible planificar el viaje.')}finally{setLoading(false)}}
 async function openHistory(){setView('history');setHistoryLoading(true);setHistoryError('');try{setHistory(await consultarCasos())}catch(err){setHistoryError(err.message)}finally{setHistoryLoading(false)}}
 async function openCase(id){try{const data=await consultarCaso(id);setResult({...data.resultado,id:data.id,action:data.action});setView('plan')}catch(err){setHistoryError(err.message)}}
 function newPlan(){setResult(null);setForm(initial);setError('');setView('plan')}
 const sample=()=>setForm({...initial,destination:'Bogotá, Colombia',interests:['Cultura','Historia','Naturaleza'],budget:'150000',hours:'5',startingPoint:'Centro de Bogotá',description:'Quiero conocer sitios culturales y caminar por lugares históricos. Prefiero un recorrido tranquilo y tener en cuenta el presupuesto.'});
 return <div className="app-shell"><Sidebar mode={mode} view={view} onPlan={()=>setView('plan')} onHistory={openHistory}/><main className="main-area"><Header mode={mode}/><div className="page-wrap"><Hero onExample={sample}/><Documentos/>
 {view==='plan'?<><section className="section-head"><div><div className="eyebrow muted">CASO 2 · TURISMO</div><h2>Diseña tu experiencia</h2><p>Intereses, presupuesto, tiempo y ubicación en un mismo itinerario.</p></div><button className="outline-btn" type="button" onClick={newPlan}>Nuevo plan</button></section><div className="work-grid"><ReporteForm form={form} update={update} onSubmit={submit} loading={loading} error={error}/><ResultadoAnalisis result={result} loading={loading} onRefresh={submit}/></div>{result&&<PlanChat key={result.id} result={result}/>}</>:<History cases={history} loading={historyLoading} error={historyError} onRefresh={openHistory} onSelect={openCase}/>}
 <Footer/></div></main></div>
}

