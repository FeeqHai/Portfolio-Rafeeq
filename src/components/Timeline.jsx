import { useEffect, useRef } from "react";
import { usePreferences } from "../hooks/usePreferences";

/**
 * Scroll timeline. The marker stays at the centre of the screen while cards pass it,
 * and each card opens its picture as it arrives.
 * Entries: { id, title, date, organisation, text, detail, tags, art }.
 */
export default function Timeline({ entries, headingLevel: Heading = "h3" }) {
  const root = useRef(null);
  const { motion } = usePreferences();
  useEffect(() => {
    const element = root.current, items = Array.from(element.querySelectorAll(".tl-entry"));
    if (!motion) { items.forEach((item) => { item.dataset.open = "true"; }); return; }
    let frame = 0;
    function update() {
      frame = 0;
      const middle = window.innerHeight / 2;
      items.forEach((item) => {
        const top = item.getBoundingClientRect().top;
        item.dataset.open = String(top < window.innerHeight * 0.62);
        item.dataset.passed = String(top + 34 < middle + 4);
      });
      const bounds = element.getBoundingClientRect();
      element.style.setProperty("--travelled", `${Math.min(Math.max(middle - bounds.top, 0), bounds.height)}px`);
    }
    function schedule() { if (!frame) frame = requestAnimationFrame(update); }
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    update();
    return () => { cancelAnimationFrame(frame); window.removeEventListener("scroll", schedule); window.removeEventListener("resize", schedule); };
  }, [motion, entries]);

  return <div className="tl" ref={root}>
    <div className="tl-rail" aria-hidden="true"><span className="tl-travelled" />{motion && <div className="tl-marker"><i /><b /><i /></div>}</div>
    {entries.map((entry, index) => <article className="tl-entry" key={entry.id}>
      <span className="tl-node" aria-hidden="true" />
      <div className="tl-card">
        <header><span className="tl-number">{String(index + 1).padStart(2, "0")}</span><Heading>{entry.title}</Heading></header>
        <div className="tl-body"><div>
          <div className="tl-art">{entry.art}</div>
          <div className="tl-text"><p>{entry.text}</p>{entry.detail && <p>{entry.detail}</p>}</div>
        </div></div>
        <footer><span>{entry.organisation}</span><span className="tl-date">{entry.date}</span></footer>
      </div>
      {entry.tags && <ul className="tl-branch" aria-label={entry.tagsLabel ?? "Tools"}>{entry.tags.map((tag) => <li key={tag}>{tag}</li>)}</ul>}
    </article>)}
  </div>;
}
