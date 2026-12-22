import { apiUrl } from "../api.js";
import Brand from "../components/Brand.jsx";
import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import examples, { hasPhotos } from "../examples.js";
import "./Landing.css";

const cards = [
  ["M2 12Q12 -3 22 12Q12 27 2 12 M15 12a3 3 0 1 1-6 0a3 3 0 1 1 6 0","Visual Backbone (Grad-CAM)","A Vision Transformer analyzes the photo. A heatmap highlights regions that influenced the prediction."],
  ["M3 6h18M3 12h18M3 18h18M8 3v6M16 9v6M10 15v6","Clinical Tabular Branch (SHAP)","SHAP estimates how symptoms such as fever, pain and itching contributed to the result."],
  ["M12 2l8 3v7q0 6-8 10-8-4-8-10V5z M8 12l3 3 5-6","Physician-in-the-Loop CDSS","Doctors can review the evidence, confirm or revise a prediction, and add notes."]
];
function Icon({d}) {
  return <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true"><path d={d}/></svg>
}
export default function Landing(){
  const [status,setStatus]=useState("Checking");
  useEffect(()=>{fetch(apiUrl("/api/health")).then(r=>r.json()).then(x=>setStatus(x.status==="ok"?"Online":"Offline")).catch(()=>setStatus("Offline"))},[]);
  return <div className="dv">
    <header className="dvwrap">
      <Brand />
      <nav><a href="#architecture">Architecture</a><a href="#conditions">Conditions</a><a href="#workflow">Clinical Workflow</a></nav>
      <div className="dvlinks"><Link to="/login">Sign In</Link><Link className="dvbtn" to="/register">Get Started →</Link></div>
    </header>
    <section className="dvhero"><div className="dvwrap">
      <div><span className="dvtag">✧　Vision Transformer + Clinical Tabular Fusion • Grad-CAM &amp; SHAP</span>
      <h1>Explainable Multimodal Diagnosis for <span>Infectious Skin Diseases</span></h1>
      <p>Upload a clinical lesion photograph alongside structured patient symptoms to explore Vision Transformer predictions, spatial Grad-CAM heatmaps, SHAP symptom attributions, and physician review.</p>
      <div className="dvactions"><Link className="dvbtn" to="/register"><Icon d="M5 17a5 5 0 0 1 1-10 7 7 0 0 1 13 3 4 4 0 0 1 0 8M12 22V11m-4 4 4-4 4 4"/>Start Skin Assessment</Link><Link className="dvbtn" to="/login"><Icon d="M4 3v6a5 5 0 0 0 10 0V3M9 14v2a5 5 0 0 0 10 0v-4M21 10a2 2 0 1 1-4 0 2 2 0 1 1 4 0"/>Sign In</Link></div>
      <div className="dvmeta"><span>{status==="Online"?"🟢 ":""}Inference API: <b>{status}</b></span> • <span>{examples.length} Conditions</span> • <span>Research model · Not for clinical use</span></div></div>
      <aside><div>Multimodal Inference Stack <span>PyTorch + FastAPI</span></div>
      {cards.map(([d,t,p])=><article key={t}><Icon d={d}/><div><strong>{t}</strong><small>{p}</small></div></article>)}</aside>
    </div></section>
    <div className="dvwrap dvbelow">
      <h2 id="architecture">End-to-End Explainable Architecture</h2><p>The model combines image features and symptoms into a single prediction.<br/>Grad-CAM and SHAP show what influenced it.</p>
      <h2 id="conditions">Conditions</h2><p>{hasPhotos ? <>Research photographs of the eight conditions · <a className="underline" href="/examples/sources.txt">Image credits</a></> : "Synthetic illustrations of the eight conditions"}</p>
      <div className="dvgrid">{examples.map(e=><figure key={e.disease}><img src={e.image} alt=""/>{e.disease}</figure>)}</div>
      <h2 id="workflow">Clinical Workflow</h2><p>Create a patient account, sign in, then upload a sample photo and select symptoms. Review the explanation, then send the case for doctor review.</p>
      <Link className="dvbtn" to="/login">Sign In →</Link>
    </div>
  </div>
}

