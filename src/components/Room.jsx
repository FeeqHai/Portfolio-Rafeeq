import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import { useNavigate } from "react-router-dom";
import base from "../assets/room/base.webp";
import LedSign from "./LedSign";
import PopCat from "./PopCat";
import { ASLEEP, AT_DESK, CLIPS, CROPS, DESK_VIEW, FACES, FPS, HIM, LAMP, OBJECTS, ROLL_TICKS, ROOM, SIGN, TV, WIDE, WINDOW, WORDS } from "../data/room";

const pictures = Object.fromEntries(Object.entries(import.meta.glob("../assets/room/*.webp", { eager: true, import: "default" })).map(([path, url]) => [path.match(/(\w+)\.webp$/)[1], url]));
const SLEEP_AFTER = 45000; // nobody has moved for this long
const MOVING = [...new Set(OBJECTS.flatMap(({ frames }) => frames ?? []).filter(Boolean))];
const place = ([left, top, right, bottom]) => ({ left: `${left * 100}%`, top: `${top * 100}%`, width: `${(right - left) * 100}%`, height: `${(bottom - top) * 100}%` });
/** Cuts his outline out of the sign's lights, for when he sits in front of it. The lights stay above the night, so they can't simply go under him. */
function behind(picture) {
  const [left, top, right, bottom] = CROPS.him, [x, y, x2, y2] = SIGN;
  const wide = (right - left) / (x2 - x), high = (bottom - top) / (y2 - y);
  const at = (offset, size) => `${(offset / (1 - size)) * 100}%`;
  return { maskImage: `url("${picture}"), linear-gradient(#000 0 0)`, maskSize: `${wide * 100}% ${high * 100}%, 100% 100%`, maskPosition: `${at((left - x) / (x2 - x), wide)} ${at((top - y) / (y2 - y), high)}, 0 0`, maskRepeat: "no-repeat", maskComposite: "exclude" };
}

const LOADING_AT_LEAST = 1800; // so the loading circle never just flashes by
const OPENING = 1500;
const STILL_ASLEEP = 1500; // how long he sleeps on once the whole room is visible

/** Loads every drawing before the room is used, him and the room first. Returns how far it is, from 0 to 1. */
function usePictures() {
  const [state, setState] = useState({ seen: false, done: 0 });
  useEffect(() => {
    let live = true;
    const load = (source) => { const image = new Image(); image.src = source; return image.decode().catch(() => {}).then(() => { if (live) setState((now) => ({ ...now, done: now.done + 1 })); }); };
    const first = [pictures.base, pictures.s0], rest = Object.values(pictures).filter((source) => !first.includes(source));
    Promise.all(first.map(load)).then(() => { if (live) { setState((now) => ({ ...now, seen: true })); rest.forEach(load); } });
    return () => { live = false; };
  }, []);
  return { seen: state.seen, progress: state.done / Object.keys(pictures).length };
}

/** The dark page with a round hole around him. The ring fills while the room loads, then the hole grows until the room is all there. */
function LoadingCircle({ stage, phase, seen, progress, onSkip }) {
  const cover = useRef(null);
  useLayoutEffect(() => {
    function measure() {
      const box = stage.current.getBoundingClientRect(), style = cover.current.style;
      const x = box.left + box.width * ASLEEP[0], y = box.top + box.height * ASLEEP[1];
      const far = Math.hypot(Math.max(x, window.innerWidth - x), Math.max(y, window.innerHeight - y));
      style.setProperty("--x", `${x}px`); style.setProperty("--y", `${y}px`);
      style.setProperty("--small", `${Math.min(box.width * 0.155, window.innerWidth * 0.42, window.innerHeight * 0.36)}px`);
      style.setProperty("--far", `${far + 4}px`);
    }
    window.scrollTo({ top: 0, behavior: "instant" });
    measure();
    const frame = requestAnimationFrame(measure); // again once a phone has scrolled him into the middle
    window.addEventListener("resize", measure);
    document.documentElement.classList.add("room-loading");
    return () => { cancelAnimationFrame(frame); window.removeEventListener("resize", measure); document.documentElement.classList.remove("room-loading"); };
  }, [stage]);
  return <div className="room-cover" ref={cover} data-phase={phase} data-seen={seen} onPointerDown={onSkip} style={{ "--opening": `${OPENING}ms` }}>
    <div className="room-cover-dark" />
    <svg className="room-ring" viewBox="0 0 100 100" role="progressbar" aria-label="Loading the room" aria-valuemin="0" aria-valuemax="100" aria-valuenow={Math.round(progress * 100)}>
      <circle cx="50" cy="50" r="49" /><circle cx="50" cy="50" r="49" pathLength="1" style={{ strokeDashoffset: 1 - progress }} />
    </svg>
  </div>;
}

/** Rafeeq's room. Pointing at an object makes him look at it; clicking it opens that section. */
export default function Room({ intro, motion, onAwake, onOutside }) {
  const navigate = useNavigate();
  const { seen, progress } = usePictures();
  const ready = progress === 1;
  const [phase, setPhase] = useState(intro ? "loading" : "open"); // loading, opening, open
  const stage = useRef(null);
  const [active, setActive] = useState(null);
  const [face, setFace] = useState(intro ? "s0" : "idle");
  const [clip, setClip] = useState(intro ? "sleep" : "idle");
  const [tick, setTick] = useState(0);
  const [roll, setRoll] = useState(0); // where his chair is: 0 facing the visitor, 4 at the desk
  const [since, setSince] = useState(0); // the tick at which the pointer reached the object
  const [asleep, setAsleep] = useState(intro);
  const [dark, setDark] = useState(intro);
  const [leaving, setLeaving] = useState(null);
  const player = useRef({ clip: intro ? "sleep" : "idle", step: 0, left: 0, sleepy: intro, name: intro ? "s0" : "idle", roll: 0, wait: 0 });
  const looking = useRef(null); // the drawing asked for by the object under the pointer
  const scroller = useRef(null);
  const nap = useRef(0), leave = useRef(0);
  const object = OBJECTS.find(({ id }) => id === active);

  // Phones see part of the room at a time. Start with him in the middle.
  useLayoutEffect(() => {
    const element = scroller.current;
    element.scrollLeft = element.scrollWidth * ASLEEP[0] - element.clientWidth / 2;
  }, []);

  // On phones the view goes with him to the desk and back, until the visitor swipes for themselves.
  const swiped = useRef(false);
  useEffect(() => {
    const element = scroller.current;
    if (swiped.current || !motion || element.scrollWidth <= element.clientWidth) return;
    const middle = ASLEEP[0] + (DESK_VIEW - ASLEEP[0]) * (roll / 4);
    element.scrollTo({ left: element.scrollWidth * middle - element.clientWidth / 2, behavior: "smooth" });
  }, [roll, motion]);

  const play = useCallback((next) => { Object.assign(player.current, { clip: next, step: 0, left: 0 }); setClip(next); }, []);
  const wake = useCallback(() => {
    clearTimeout(nap.current);
    nap.current = setTimeout(() => { player.current.sleepy = true; }, SLEEP_AFTER);
    if (!player.current.sleepy) return;
    player.current.sleepy = false;
    setAsleep(false); setDark(false);
    play("wake");
    onAwake();
  }, [onAwake, play]);

  // First visit: the circle while the pictures come in, then it opens, he sleeps on for a moment, and wakes up.
  useEffect(() => {
    if (phase !== "loading" || !ready) return;
    const timer = setTimeout(() => setPhase(motion ? "opening" : "open"), motion ? Math.max(0, LOADING_AT_LEAST - performance.now()) + 300 : 0);
    return () => clearTimeout(timer);
  }, [phase, ready, motion]);
  useEffect(() => {
    if (phase !== "opening") return;
    const timer = setTimeout(() => setPhase("open"), OPENING);
    return () => clearTimeout(timer);
  }, [phase]);
  useEffect(() => {
    if (!intro || phase !== "open") return;
    const timer = setTimeout(wake, motion ? STILL_ASLEEP : 0);
    return () => clearTimeout(timer);
  }, [intro, phase, motion, wake]);
  const skip = useCallback(() => { if (ready) setPhase((now) => (now === "loading" ? "opening" : now)); }, [ready]);
  useEffect(() => {
    nap.current = setTimeout(() => { player.current.sleepy = true; }, SLEEP_AFTER);
    return () => { clearTimeout(nap.current); clearTimeout(leave.current); };
  }, []);
  useEffect(() => {
    const press = phase === "open" ? wake : skip;
    window.addEventListener("keydown", press);
    return () => window.removeEventListener("keydown", press);
  }, [phase, wake, skip]);

  useEffect(() => {
    if (!motion || !seen) return;
    const timer = setInterval(() => {
      const state = player.current;
      setTick((current) => current + 1);
      const target = AT_DESK.includes(looking.current ?? state.name) ? 4 : 0;
      if (state.roll !== target) { // the chair rolls first, everything else waits
        state.wait = (state.wait + 1) % ROLL_TICKS;
        if (state.wait === 0) { state.roll += Math.sign(target - state.roll); setRoll(state.roll); }
        return;
      }
      if (state.left > 0) { state.left -= 1; return; }
      if (state.step >= CLIPS[state.clip].length) {
        state.clip = state.clip === "doze" || (state.clip === "sleep" && state.sleepy) ? "sleep" : state.sleepy ? "doze" : "idle";
        state.step = 0;
        setClip(state.clip);
        if (state.clip === "sleep") setAsleep(true);
      }
      const [name, held] = CLIPS[state.clip][state.step];
      setFace(name); state.name = name; state.step += 1; state.left = held - 1;
    }, 1000 / FPS);
    return () => clearInterval(timer);
  }, [motion, seen]);

  function point(id) { setActive(id); setSince(tick); }
  function open(event, target) {
    if (event.metaKey || event.ctrlKey || event.shiftKey) return;
    event.preventDefault();
    if (!target.to) { onOutside(); return; }
    if (!motion) { navigate(target.to); return; }
    setLeaving(target);
    leave.current = setTimeout(() => navigate(target.to), 420);
  }

  const busy = asleep || ["wake", "poke", "doze"].includes(clip);
  const wanted = object && !busy ? object.look : face;
  useEffect(() => { looking.current = object && !busy ? object.look : null; }, [object, busy]);
  const typing = object && !busy ? ["t2", "t3"][Math.floor(tick / 2) % 2] : AT_DESK.includes(face) ? face : "t2";
  const shown = !motion ? (object?.look === "type" ? "t2" : object?.look ?? "idle")
    : roll === 4 ? typing : roll > 0 ? `r${roll}` : AT_DESK.includes(wanted) ? "idle" : wanted;
  const flip = Math.floor(tick / 3) % 2;
  const step = Math.floor((tick - since) / 2);
  const moving = object?.frames && !busy && (motion ? object.frames[object.hold ? Math.min(step, object.frames.length - 1) : step % object.frames.length] : object.frames[1]);
  const crop = (name, box, visible) => <img key={name} src={pictures[name]} alt="" aria-hidden="true" draggable={false} style={{ ...place(box), visibility: visible ? "visible" : "hidden" }} />;

  return <><div className="room" ref={scroller} data-ready={ready} data-dark={dark} data-intro={intro} onPointerMove={intro ? undefined : wake} onPointerDown={wake} onTouchMove={() => { swiped.current = true; }}>
    <div className="room-stage" ref={stage} style={{ aspectRatio: `${ROOM.width} / ${ROOM.height}`, ...(leaving && { transformOrigin: `${leaving.tag[0] * 100}% ${leaving.tag[1] * 100}%` }) }} data-leaving={Boolean(leaving)}>
      <img className="room-base" src={base} width={ROOM.width} height={ROOM.height} alt="Rafeeq’s room, with his desk, laptop and screens, a television, framed certificates, dumbbells and an open door" fetchPriority="high" draggable={false} />
      <span className="room-tv" style={place(TV)}><PopCat isOpen={active === "playground" && (motion ? flip === 1 : true)} /></span>
      {FACES.map((name) => crop(name, WIDE.includes(name) ? CROPS.wide : CROPS.him, shown === name))}
      {MOVING.map((name) => crop(name, CROPS[name.slice(0, 4)], moving === name))}
      <span className="room-night" aria-hidden="true" />
      <LedSign words={WORDS} running={motion} style={{ ...place(SIGN), ...(roll > 1 && behind(pictures[shown])) }} />
      <button type="button" className="room-spot" style={place(HIM)} aria-label="Say hi to Rafeeq’s character" onClick={() => { if (!player.current.sleepy && player.current.clip !== "wake") play("poke"); }} />
      <button type="button" className="room-spot" style={place(WINDOW)} aria-label="Lights" aria-pressed={!dark} onClick={() => setDark(!dark)} />
      {roll === 4 && <span className="room-spot" style={place(LAMP)} aria-hidden="true" onClick={() => setDark(!dark)} />}
      {OBJECTS.map((item) => {
        const props = { className: "room-spot", style: place(item.area), "aria-label": item.label, onClick: (event) => open(event, item),
          onPointerEnter: () => point(item.id), onPointerLeave: () => setActive(null), onFocus: () => point(item.id), onBlur: () => setActive(null) };
        return item.to ? <a key={item.id} href={`#${item.to}`} {...props} /> : <button key={item.id} type="button" {...props} />;
      })}
      {OBJECTS.map((item) => <span key={item.id} className="room-tag" aria-hidden="true" data-below={item.below} data-active={active === item.id} style={{ left: `${item.tag[0] * 100}%`, top: `${item.tag[1] * 100}%` }}>{item.label}</span>)}
      {asleep && motion && <span className="room-zzz" aria-hidden="true"><b>z</b><b>z</b><b>z</b></span>}
    </div>
  </div>
  {phase !== "open" && <LoadingCircle stage={stage} phase={phase} seen={seen} progress={progress} onSkip={skip} />}</>;
}
