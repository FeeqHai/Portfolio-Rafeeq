import { useEffect, useRef } from "react";
import { createPortal } from "react-dom";

/** "View project" label that stands in for the mouse pointer over the project cards. */
export default function ViewPill({ area }) {
  const pill = useRef(null);
  useEffect(() => {
    const node = pill.current, stack = area.current;
    let frame = 0, last = 0, x = 0, y = 0, targetX = 0, targetY = 0, over = false;
    function place() { node.style.transform = `translate3d(${x}px, ${y}px, 0)`; }
    function follow(time) {
      // Time-based, so it feels the same on 60Hz and 144Hz screens.
      const share = 1 - Math.exp(-Math.min(time - last, 40) / 22);
      last = time;
      x += (targetX - x) * share; y += (targetY - y) * share;
      const settled = Math.abs(targetX - x) + Math.abs(targetY - y) < 0.2;
      if (settled) { x = targetX; y = targetY; }
      place();
      frame = settled ? 0 : requestAnimationFrame(follow);
    }
    function show(next) { if (over !== next) { over = next; node.dataset.visible = String(next); } }
    function move(event) {
      if (event.pointerType !== "mouse") return;
      targetX = event.clientX; targetY = event.clientY;
      const onCard = Boolean(event.target.closest?.(".stack-card"));
      if (onCard && !over) { x = targetX; y = targetY; place(); }
      show(onCard);
      if (onCard && !frame) { last = performance.now(); frame = requestAnimationFrame(follow); }
    }
    function hide() { show(false); }
    window.addEventListener("pointermove", move, { passive: true });
    window.addEventListener("blur", hide);
    document.documentElement.addEventListener("pointerleave", hide);
    stack.addEventListener("pointerleave", hide);
    return () => {
      cancelAnimationFrame(frame);
      window.removeEventListener("pointermove", move);
      window.removeEventListener("blur", hide);
      document.documentElement.removeEventListener("pointerleave", hide);
      stack.removeEventListener("pointerleave", hide);
    };
  }, [area]);
  return createPortal(<div ref={pill} className="view-pill" data-visible="false" aria-hidden="true"><span>View project</span></div>, document.body);
}
