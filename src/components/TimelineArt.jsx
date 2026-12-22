import { useRef } from "react";
import useOnScreen from "../hooks/useOnScreen";

/** Diagram of the service-order workflow described in the entry it belongs to. */
export function WorkflowArt() {
  const root = useRef(null);
  useOnScreen(root);
  const steps = [["Requester", 88], ["Planner", 250], ["Mechanical engineer", 412]];
  return <div ref={root} className="art-workflow"><svg viewBox="0 0 500 250" role="img" aria-label="Service order passing from requester to planner to mechanical engineer">
    <defs><pattern id="dot-grid" width="14" height="14" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r=".8" fill="#3b454b" /></pattern></defs>
    <rect width="500" height="250" fill="url(#dot-grid)" />
    <path className="flow-line" d="M88 125H412" />
    <rect className="flow-token" x="-6" y="-6" width="12" height="12" />
    {steps.map(([label, x], index) => <g key={label} transform={`translate(${x} 125)`}>
      <rect x="-28" y="-28" width="56" height="56" fill="#0d1114" stroke={index === 1 ? "#c6f79c" : "#87939a"} />
      <text y="6" textAnchor="middle" className="flow-number">{["RQ", "PL", "ME"][index]}</text>
      <text y="-44" textAnchor="middle" className="flow-label">{label}</text>
    </g>)}
    <text x="250" y="213" textAnchor="middle" className="flow-label">Service order</text>
  </svg></div>;
}

/** One or more photos or screenshots in a thin frame. */
export function PictureArt({ images }) {
  return <div className={`art-pictures count-${images.length}`}>{images.map(([src, alt, position]) => <img key={src} src={src} alt={alt} loading="lazy" style={position ? { objectPosition: position } : undefined} />)}</div>;
}
