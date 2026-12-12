const API=import.meta.env.VITE_API_URL||'http://127.0.0.1:8000/api';
async function request(path,options={}){const response=await fetch(`${API}${path}`,options);let data={};try{data=await response.json()}catch{data={}}if(!response.ok){const detail=data.detail;throw new Error(typeof detail==='string'?detail:Array.isArray(detail)?detail.map(x=>x.msg||'Dato inválido').join(' · '):'Solicitud inválida o error del servidor')}return data}
export const consultarEstado=()=>request('/health');
export const consultarCasos=()=>request('/casos');
export const consultarCaso=id=>request(`/casos/${id}`);
export const cargarDocumento=file=>{const f=new FormData();f.append('archivo',file);return request('/documentos',{method:'POST',body:f})};
export function planificar(form){const f=new FormData();f.append('destination',form.destination);f.append('interests_json',JSON.stringify(form.interests));f.append('budget_cop',form.budget);f.append('hours_available',form.hours);f.append('starting_point',form.startingPoint);f.append('description',form.description);if(form.coordinates){f.append('origin_lat',form.coordinates.latitude);f.append('origin_lon',form.coordinates.longitude)}if(form.image)f.append('imagen',form.image);return request('/plan',{method:'POST',body:f})}
export const confirmarItinerario=id=>request(`/itinerarios/${id}/confirmar`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({confirm:true,note:'Confirmado desde la interfaz'})});
export const obtenerChat=id=>request(`/chat/${id}`);
export const conversar=(id,text)=>request(`/chat/${id}`,{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({text})});
