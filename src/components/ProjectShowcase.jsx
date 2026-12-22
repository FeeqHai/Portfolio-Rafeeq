import { useEffect, useRef, useState } from "react";
import { ArrowDown, ArrowLeft, ArrowRight, ArrowUpRight } from "lucide-react";
import { projects } from "../data/portfolio";
import { usePreferences } from "../hooks/usePreferences";
import useMediaQuery from "../hooks/useMediaQuery";
import ProjectCover from "./ProjectCover";
import ProjectDialog from "./ProjectDialog";
import Scramble from "./Scramble";
import SectionLabel from "./SectionLabel";

const clamp = (value, min, max) => Math.min(max, Math.max(min, value));
const last = projects.length - 1;
const stepSize = () => window.innerHeight * 0.6;

export default function ProjectShowcase() {
  const track = useRef(null), stage = useRef(null);
  const [base, setBase] = useState(0); // Front of the stack, set by scrolling.
  const [peek, setPeek] = useState(null); // A card further back, opened by hovering.
  const [selected, setSelected] = useState(null);
  const { motion } = usePreferences();
  const roomy = useMediaQuery("(min-width: 900px) and (min-height: 620px)");
  const enhanced = roomy && motion;
  const shown = enhanced && peek !== null ? Math.max(peek, base) : base;

  useEffect(() => {
    if (!enhanced) return;
    let frame = 0;
    function update() {
      frame = 0;
      const top = track.current?.getBoundingClientRect().top ?? 0;
      const next = clamp(Math.round(-top / stepSize()), 0, last);
      setBase((previous) => {
        if (previous !== next) setPeek(null);
        return next;
      });
    }
    function schedule() { if (!frame) frame = requestAnimationFrame(update); }
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    update();
    return () => { cancelAnimationFrame(frame); window.removeEventListener("scroll", schedule); window.removeEventListener("resize", schedule); };
  }, [enhanced]);

  function goTo(index) {
    const top = window.scrollY + track.current.getBoundingClientRect().top;
    setPeek(null);
    window.scrollTo({ top: top + clamp(index, 0, last) * stepSize(), behavior: "smooth" });
  }
  function lean(event) {
    const bounds = stage.current.getBoundingClientRect();
    stage.current.style.setProperty("--lean-x", (event.clientX - bounds.left) / bounds.width - 0.5);
    stage.current.style.setProperty("--lean-y", (event.clientY - bounds.top) / bounds.height - 0.5);
  }
  function placement(index) {
    if (index < base) return "gone";
    return index < shown ? "lowered" : index === shown ? "shown" : "waiting";
  }

  const project = projects[shown];
  if (!enhanced) {
    return <section className="work-section" id="work" data-section="01|Selected work" aria-label="Selected work">
      <SectionLabel number="01">Selected work</SectionLabel>
      <div className="project-list">
        {projects.map((item) => <article key={item.id} className={`project-row tone-${item.id}`}>
          <button className="cover-button" onClick={() => setSelected(item)} aria-label={`View project: ${item.title}`}>
            <ProjectCover id={item.id} /><span className="view-project">View project <ArrowUpRight size={14} /></span>
          </button>
          <div className="row-meta"><h3>{item.title}</h3><p className="mono">{item.year}</p><p>{item.category}</p></div>
        </article>)}
      </div>
      {selected && <ProjectDialog key={selected.id} project={selected} onClose={() => setSelected(null)} />}
    </section>;
  }

  return <section className="work-section is-enhanced" id="work" data-section="01|Selected work" aria-label="Selected work">
    <div ref={track} className="stack-track" style={{ height: `calc(100svh + ${last * 60}vh)` }}>
      <div ref={stage} className={`stack-stage tone-${project.id}`} onPointerMove={lean}>
        <div className="stack-glow" aria-hidden="true" />
        <SectionLabel number="01" aside={<div className="stack-controls">
          <span className="scroll-hint">Scroll or hover to explore <ArrowDown size={14} /></span>
          <button className="square-button" onClick={() => goTo(base - 1)} disabled={base === 0} aria-label="Previous project"><ArrowLeft size={17} /></button>
          <button className="square-button" onClick={() => goTo(base + 1)} disabled={base === last} aria-label="Next project"><ArrowRight size={17} /></button>
        </div>}>Selected work</SectionLabel>
        <div className="stack-layout">
          <div className="stack-info">
            <div key={project.id} className="stack-copy" aria-live="polite"><p className="mono">{project.year}</p><h3>{project.title}</h3><p>{project.category}</p></div>
            <div className="stack-index" role="group" aria-label="Choose a project">{projects.map((item, index) => <button key={item.id} onClick={() => goTo(index)} aria-label={`Show ${item.title}`} aria-pressed={shown === index}>{String(index + 1).padStart(2, "0")}</button>)}</div>
          </div>
          <div className="stack" onPointerLeave={() => setPeek(null)}>
            <div className="stack-cards">
              {projects.map((item, index) => {
                const place = placement(index);
                return <article key={item.id} className={`stack-card tone-${item.id}`} data-place={place} style={{ "--depth": Math.max(0, index - base), zIndex: projects.length - index }}
                  onPointerMove={(event) => { if ((event.movementX || event.movementY) && event.pointerType === "mouse" && peek !== index) setPeek(index); }}>
                  <button className="cover-button" tabIndex={place === "shown" ? 0 : -1} aria-hidden={place !== "shown"} aria-label={`View project: ${item.title}`} onClick={() => place === "shown" ? setSelected(item) : setPeek(index)}>
                    <ProjectCover id={item.id} />
                    <span className="view-project"><Scramble>View project</Scramble> <ArrowUpRight size={14} /></span>
                  </button>
                </article>;
              })}
            </div>
          </div>
        </div>
      </div>
    </div>
    {selected && <ProjectDialog key={selected.id} project={selected} onClose={() => setSelected(null)} />}
  </section>;
}
