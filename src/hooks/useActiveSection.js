import { useEffect, useState } from "react";
import { useLocation } from "react-router-dom";

/** The home-page section currently crossing the middle of the screen, or null above the first one. */
export default function useActiveSection() {
  const { pathname } = useLocation();
  const [active, setActive] = useState(null);
  useEffect(() => {
    let frame = 0;
    function update() {
      frame = 0;
      const page = document.documentElement;
      const atEnd = page.scrollHeight - window.innerHeight - window.scrollY < 4 && window.scrollY > 0;
      let current = null;
      document.querySelectorAll("[data-section]").forEach((section) => {
        if (atEnd || section.getBoundingClientRect().top < window.innerHeight * 0.5) current = section;
      });
      setActive((previous) => {
        if (!current) return null;
        if (previous?.id === current.id) return previous;
        const [number, name] = current.dataset.section.split("|");
        return { id: current.id, number, name };
      });
    }
    function schedule() { if (!frame) frame = requestAnimationFrame(update); }
    window.addEventListener("scroll", schedule, { passive: true });
    window.addEventListener("resize", schedule);
    schedule();
    return () => { cancelAnimationFrame(frame); window.removeEventListener("scroll", schedule); window.removeEventListener("resize", schedule); };
  }, [pathname]);
  return active;
}
