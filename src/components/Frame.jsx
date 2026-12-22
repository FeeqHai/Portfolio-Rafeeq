import { useEffect, useRef } from "react";
import { useLocation } from "react-router-dom";
import useActiveSection from "../hooks/useActiveSection";
import Clock from "./Clock";

const pages = { "/projects": "Selected work", "/about": "About", "/academic": "Education", "/experience": "Milestones", "/resume": "Resume" };

/** Persistent page frame: current section and clock below, scroll position on both sides. */
export default function Frame() {
  const { pathname } = useLocation();
  const section = useActiveSection();
  const left = useRef(null), right = useRef(null);
  useEffect(() => {
    let frame = 0;
    function update() {
      frame = 0;
      const y = Math.max(0, Math.round(window.scrollY));
      const range = document.documentElement.scrollHeight - window.innerHeight;
      left.current.textContent = `Y ${String(y).padStart(5, "0")}`;
      right.current.textContent = `${String(Math.round((range > 0 ? Math.min(1, y / range) : 0) * 100)).padStart(3, "0")} %`;
    }
    function schedule() { if (!frame) frame = requestAnimationFrame(update); }
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    schedule();
    return () => { cancelAnimationFrame(frame); window.removeEventListener("scroll", schedule); window.removeEventListener("resize", schedule); };
  }, [pathname]);
  return <div className="page-frame mono" aria-hidden="true">
    <div className="frame-bottom"><span>{pages[pathname] ? "—" : section?.number ?? "00"}</span><span>{pages[pathname] ?? section?.name ?? "Index"}</span><i /><Clock /></div>
    <div className="frame-side frame-left"><span ref={left} /></div>
    <div className="frame-side frame-right"><span ref={right} /></div>
  </div>;
}
