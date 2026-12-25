import { useLocation } from "react-router-dom";
import useActiveSection from "../hooks/useActiveSection";
import Clock from "./Clock";

const pages = { "/projects": "Projects", "/journey": "Experience & Education", "/playground": "Playground", "/about": "About", "/academic": "Education", "/experience": "Milestones", "/resume": "Resume" };

/** Persistent page frame: current section and clock along the bottom. */
export default function Frame() {
  const { pathname } = useLocation();
  const section = useActiveSection();
  return <div className="page-frame mono" aria-hidden="true">
    <div className="frame-bottom">{!pages[pathname] && <span className="frame-number">{section?.number ?? "00"}</span>}<span>{pages[pathname] ?? section?.name ?? "Index"}</span><i /><Clock /></div>
  </div>;
}
