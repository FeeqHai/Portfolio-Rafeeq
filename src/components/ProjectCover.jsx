import inspectionDashboard from "../assets/iptroDashboard.webp";
import inspectionLogin from "../assets/shots/t-inspection-login.webp";
import masakModels from "../assets/shots/masak-models.webp";
import masakTechniques from "../assets/shots/masak-techniques.webp";
import ideasHome from "../assets/ideasWeli.webp";
import ideasAbout from "../assets/shots/t-ideas-about.webp";
import foodDashboard from "../assets/HomePageWad.webp";
import foodLogin from "../assets/shots/food-login.webp";
import srsDashboard from "../assets/shots/srs-dashboard.webp";
import srsPatrol from "../assets/shots/srs-patrol.webp";
import srsLogin from "../assets/shots/srs-login.webp";

function Laptop({ src, className = "" }) {
  return <div className={`laptop ${className}`}>
    <div className="laptop-lid"><img src={src} alt="" draggable={false} /></div>
    <div className="laptop-base" />
  </div>;
}

function Phone({ src, className = "" }) {
  return <div className={`phone ${className}`}><img src={src} alt="" draggable={false} /></div>;
}

function Panel({ src, className = "" }) {
  return <div className={`panel ${className}`}><img src={src} alt="" draggable={false} /></div>;
}

export function Bowl({ className = "" }) {
  return <svg className={`bowl ${className}`} viewBox="0 0 120 110" fill="none" stroke="currentColor" strokeWidth="6" strokeLinecap="round" strokeLinejoin="round" aria-hidden="true">
    <path className="steam" d="M42 40c-7-8 7-13 0-22" /><path className="steam" d="M60 40c-8-10 8-17 0-30" /><path className="steam" d="M78 40c-7-8 7-13 0-22" />
    <path d="M10 54h100c0 24-15 40-34 44H44C25 94 10 78 10 54Z" fill="currentColor" stroke="none" /><path d="M40 105h40" />
  </svg>;
}

const artwork = {
  inspection: <>
    <Panel src={inspectionLogin} className="inspection-login" />
    <Laptop src={inspectionDashboard} className="inspection-laptop" />
  </>,
  masakgram: <>
    <div className="masak-mark"><Bowl /><p>MasakGram<br />Prompt</p></div>
    <Panel src={masakTechniques} className="masak-back" />
    <Panel src={masakModels} className="masak-front" />
  </>,
  ideas: <>
    <p className="ideas-word">IDEAS</p>
    <Panel src={ideasAbout} className="ideas-about" />
    <Laptop src={ideasHome} className="ideas-laptop" />
  </>,
  "srs-patrol": <>
    <div className="srs-disc" />
    <p className="srs-word">SRS</p>
    <Phone src={srsLogin} className="srs-left" />
    <Phone src={srsPatrol} className="srs-right" />
    <Phone src={srsDashboard} className="srs-front" />
  </>,
  food: <>
    <Laptop src={foodDashboard} className="food-laptop" />
    <Panel src={foodLogin} className="food-login" />
  </>,
};

/** Composed artwork for one project. Every screen shown is a real screenshot. */
export default function ProjectCover({ id, className = "" }) {
  return <div className={`cover-art cover-${id} ${className}`} aria-hidden="true"><div className="cover-scene">{artwork[id]}</div></div>;
}
