import { useEffect, useRef } from "react";
import useMediaQuery from "../hooks/useMediaQuery";

/** Solid dot with a softer disc trailing behind it. Both invert what they pass over. */
export default function InvertCursor() {
  const cursor = useRef(null);
  const enabled = useMediaQuery("(min-width: 900px) and (hover: hover) and (pointer: fine) and (prefers-reduced-motion: no-preference)");
  useEffect(() => {
    if (!enabled) return;
    const node = cursor.current, [disc, dot] = node.children;
    let frame = 0, x = -100, y = -100, trailX = x, trailY = y, shown = false, hidden = false;
    function follow() {
      trailX += (x - trailX) * 0.16; trailY += (y - trailY) * 0.16;
      dot.style.transform = `translate3d(${x}px, ${y}px, 0)`;
      disc.style.transform = `translate3d(${trailX}px, ${trailY}px, 0)`;
      frame = !hidden && Math.abs(x - trailX) + Math.abs(y - trailY) > 0.2 ? requestAnimationFrame(follow) : 0;
    }
    function move(event) {
      if (event.pointerType === "touch") return;
      x = event.clientX; y = event.clientY;
      if (!shown) { shown = true; trailX = x; trailY = y; node.dataset.visible = "true"; document.documentElement.classList.add("custom-cursor"); }
      if (hidden) { trailX = x; trailY = y; return; }
      if (!frame) frame = requestAnimationFrame(follow);
    }
    function hover(event) {
      const target = event.target;
      hidden = Boolean(target.closest?.(".stack-card")); // The "View project" label is the pointer there.
      node.dataset.mode = hidden ? "hidden" : target.closest?.("a, button, summary") ? "control" : target.closest?.("[data-cursor='large']") ? "large" : "default";
    }
    function hide() { shown = false; node.dataset.visible = "false"; document.documentElement.classList.remove("custom-cursor"); }
    window.addEventListener("pointermove", move, { passive: true });
    window.addEventListener("pointerover", hover);
    document.addEventListener("pointerleave", hide);
    window.addEventListener("blur", hide);
    document.addEventListener("keydown", hide);
    return () => {
      cancelAnimationFrame(frame); hide();
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerover", hover);
      document.removeEventListener("pointerleave", hide);
      window.removeEventListener("blur", hide);
      document.removeEventListener("keydown", hide);
    };
  }, [enabled]);
  return enabled ? <div ref={cursor} className="invert-cursor" aria-hidden="true"><span className="cursor-disc"><i /></span><span className="cursor-dot"><i /></span></div> : null;
}
