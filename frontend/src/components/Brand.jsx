import { Link } from "react-router-dom";

export default function Brand() {
  return <Link to="/" className="dvbrand">
    <i><svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="1.8" strokeLinejoin="round"><path d="M1 12h5l4-10 5 20 3-10h5"/></svg></i>
    <div>DermaViT <span>XAI</span><small>Explainable Multimodal Skin CDSS</small></div>
  </Link>;
}
