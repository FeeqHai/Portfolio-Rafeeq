import { useEffect, useRef } from "react";
const format = new Intl.DateTimeFormat("en-GB", { timeZone: "Asia/Kuala_Lumpur", hour: "2-digit", minute: "2-digit", second: "2-digit" });

/** Live Malaysia time. Decorative, so it stays out of the accessibility tree. */
export default function Clock() {
  const node = useRef(null);
  useEffect(() => {
    const tick = () => { node.current.textContent = `MYT ${format.format(new Date())}`; };
    tick();
    const timer = setInterval(tick, 1000);
    return () => clearInterval(timer);
  }, []);
  return <span ref={node} className="clock" aria-hidden="true" />;
}
