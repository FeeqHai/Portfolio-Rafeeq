import { useEffect, useRef } from "react";
import { usePreferences } from "../hooks/usePreferences";

const glyphs = "ABCDEFGHJKLMNPRSTUVXYZ0123456789/<>+=*";

/** Mono label that briefly scrambles when its button or link is hovered or focused. */
export default function Scramble({ children }) {
  const root = useRef(null);
  const { motion } = usePreferences();
  useEffect(() => {
    const node = root.current, control = node.closest("a, button");
    if (!motion || !control) return;
    let timer = 0;
    function run() {
      clearInterval(timer);
      const started = performance.now(), duration = 420;
      timer = setInterval(() => {
        const settled = Math.floor(((performance.now() - started) / duration) * children.length);
        if (settled >= children.length) { clearInterval(timer); node.textContent = children; return; }
        node.textContent = Array.from(children, (letter, index) => index < settled || letter === " " ? letter : glyphs[Math.floor(Math.random() * glyphs.length)]).join("");
      }, 32);
    }
    control.addEventListener("pointerenter", run);
    control.addEventListener("focus", run);
    return () => {
      clearInterval(timer); node.textContent = children;
      control.removeEventListener("pointerenter", run); control.removeEventListener("focus", run);
    };
  }, [motion, children]);
  return <><span className="sr-only">{children}</span><span ref={root} className="scramble" aria-hidden="true">{children}</span></>;
}
