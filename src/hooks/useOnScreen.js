import { useEffect } from "react";

/** Marks an element with data-onscreen, so its looping CSS animations can pause while nobody can see them. */
export default function useOnScreen(ref) {
  useEffect(() => {
    const node = ref.current;
    const observer = new IntersectionObserver(([entry]) => { node.dataset.onscreen = String(entry.isIntersecting); });
    observer.observe(node);
    return () => observer.disconnect();
  }, [ref]);
}
