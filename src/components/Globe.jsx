import { useEffect, useRef } from "react";
import { usePreferences } from "../hooks/usePreferences";
import ProjectCover from "./ProjectCover";
import dashboard from "../assets/iptroDashboard.webp";
import inspection from "../assets/shots/t-inspection.webp";
import inspectionLogin from "../assets/shots/t-inspection-login.webp";
import food from "../assets/shots/t-food.webp";
import foodLogin from "../assets/shots/t-food-login.webp";
import ideas from "../assets/shots/t-ideas.webp";
import ideasAbout from "../assets/shots/t-ideas-about.webp";
import masakModels from "../assets/shots/t-masak-models.webp";
import masakTechniques from "../assets/shots/t-masak-techniques.webp";
import masakBatch from "../assets/shots/t-masak-batch.webp";
import srsAdmin from "../assets/shots/t-srs-admin.webp";
import srsDashboard from "../assets/shots/srs-dashboard.webp";
import srsPatrol from "../assets/shots/srs-patrol.webp";
import srsLogin from "../assets/shots/srs-login.webp";
import srsIncidents from "../assets/shots/srs-incidents.webp";
import resume from "../assets/shots/t-resume.webp";

// Three latitude rings. Each entry is a cover drawing or a screenshot, with its shape.
const rings = [
  { latitude: 35, start: 20, cards: [["art", "food"], ["phone", srsPatrol], ["wide", ideas], ["art", "srs-patrol"], ["wide", masakBatch], ["page", resume]] },
  { latitude: 0, start: 0, cards: [["art", "ideas"], ["phone", srsDashboard], ["wide", foodLogin], ["art", "masakgram"], ["wide", masakTechniques], ["phone", srsLogin], ["wide", srsAdmin], ["wide", inspectionLogin]] },
  { latitude: -35, start: 48, cards: [["art", "inspection"], ["wide", ideasAbout], ["phone", srsIncidents], ["wide", masakModels], ["wide", food], ["wide", inspection]] },
];
const cards = rings.flatMap(({ latitude, start, cards: items }) => items.map(([shape, value], index) => ({
  shape, value, latitude, longitude: start + (index * 360) / items.length,
})));
const toRadians = Math.PI / 180;

export default function Globe({ ready }) {
  const root = useRef(null), globe = useRef(null), panel = useRef(null);
  const kept = useRef({ spin: -24, growth: 0 });
  const { motion } = usePreferences();

  useEffect(() => {
    const scene = root.current, sphere = globe.current, front = panel.current;
    const nodes = Array.from(sphere.querySelectorAll(".globe-card"));
    let frame = 0, last = 0, visible = false, width = 0;
    let spin = kept.current.spin, velocity = 0, growth = motion ? kept.current.growth : 1;
    let targetX = 0, targetY = 0, leanX = 0, leanY = 0, grabbed = null;

    function draw(time = 0) {
      const delta = last ? Math.min(time - last, 40) : 0;
      last = time;
      if (ready && growth < 1) growth = Math.min(1, growth + delta / 1500);
      const eased = 1 - (1 - growth) ** 4;
      if (motion && !grabbed) spin += delta * 0.0075 + velocity * delta;
      velocity *= 0.95;
      leanX += (targetX - leanX) * 0.05;
      leanY += (targetY - leanY) * 0.05;
      const fullRadius = width * 0.43;
      const radius = fullRadius * (0.25 + eased * 0.75);
      const size = Math.min(1.25, fullRadius / 290);
      const pitch = -5 - leanY * 9;
      sphere.style.transform = `rotateX(${pitch}deg) rotateY(${spin + leanX * 10}deg)`;
      sphere.style.setProperty("--radius", `${radius}px`);
      const yaw = (spin + leanX * 10) * toRadians;
      nodes.forEach((node, index) => {
        const { latitude, longitude } = cards[index];
        const depth = Math.cos(latitude * toRadians) * Math.cos(longitude * toRadians + yaw);
        node.style.transform = `rotateY(${longitude}deg) rotateX(${latitude}deg) translateZ(${radius}px) scale(${size})`;
        node.style.opacity = String(Math.min(1, 0.7 + depth * 0.56) * eased);
        const layer = depth > 0.1 ? "near" : depth > -0.45 ? "middle" : "far";
        if (node.dataset.layer !== layer) node.dataset.layer = layer;
      });
      front.style.transform = `translate(-50%, -50%) translateZ(${radius * 0.98}px) rotateY(${-17 + leanX * 14}deg) rotateX(${7 - leanY * 10}deg) rotateZ(1.5deg) scale(${0.7 + eased * 0.3})`;
      front.style.opacity = String(eased);
      frame = motion && visible && !document.hidden ? requestAnimationFrame(draw) : 0;
    }
    function start() { cancelAnimationFrame(frame); last = 0; width = scene.clientWidth; draw(); }
    const observer = new IntersectionObserver(([entry]) => { visible = entry.isIntersecting; start(); });
    observer.observe(scene);
    const resize = new ResizeObserver(start);
    resize.observe(scene);

    function move(event) {
      const bounds = scene.getBoundingClientRect();
      targetX = Math.max(-1, Math.min(1, ((event.clientX - bounds.left) / bounds.width - 0.5) * 1.4));
      targetY = Math.max(-1, Math.min(1, ((event.clientY - bounds.top) / bounds.height - 0.5) * 1.4));
      if (grabbed) {
        const travelled = event.clientX - grabbed.x;
        spin += travelled * 0.22;
        velocity = Math.max(-0.12, Math.min(0.12, travelled * 0.012));
        grabbed.x = event.clientX;
        if (!motion) draw();
      }
    }
    function grab(event) { grabbed = { x: event.clientX }; scene.dataset.grabbed = "true"; }
    function release() { grabbed = null; scene.dataset.grabbed = "false"; }
    window.addEventListener("pointermove", move, { passive: true });
    window.addEventListener("pointerup", release);
    window.addEventListener("pointercancel", release);
    scene.addEventListener("pointerdown", grab);
    document.addEventListener("visibilitychange", start);
    const store = kept.current;
    return () => {
      store.spin = spin; store.growth = growth;
      cancelAnimationFrame(frame); observer.disconnect(); resize.disconnect();
      window.removeEventListener("pointermove", move);
      window.removeEventListener("pointerup", release);
      window.removeEventListener("pointercancel", release);
      scene.removeEventListener("pointerdown", grab);
      document.removeEventListener("visibilitychange", start);
    };
  }, [motion, ready]);

  return <div className="globe-scene" ref={root} aria-hidden="true">
    <div className="globe" ref={globe}>
      {[35, 0, -35].map((latitude) => <span key={latitude} className="globe-ring" style={{ "--latitude": `${latitude}deg` }} />)}
      {cards.map(({ shape, value, latitude, longitude }) => <div key={`${latitude}-${longitude}`} className={`globe-card is-${shape}`}>
        {shape === "art" ? <ProjectCover id={value} /> : <img src={value} alt="" draggable={false} />}
      </div>)}
    </div>
    <div className="globe-panel" ref={panel}><img src={dashboard} alt="" draggable={false} /></div>
    <span className="glyph glyph-a">△</span><span className="glyph glyph-b">◇</span><span className="glyph glyph-c">○</span><span className="glyph glyph-d" /><span className="glyph glyph-e" /><span className="glyph glyph-f" />
  </div>;
}
