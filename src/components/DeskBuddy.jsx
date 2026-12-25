import { useCallback, useEffect, useLayoutEffect, useRef, useState } from "react";
import sheetUrl from "../assets/buddy/desk.webp";
import sheet from "../assets/buddy/desk.json";
import { SLEEP, WAKE, TYPE, HELLO, DOZE, STILL, FPS, DRAG_AT, breath } from "../data/deskTimeline";

const DRAG_MS = 950;
const DOZE_AFTER = 1200; // how long he keeps typing once nobody is hovering
const DOZE_AFTER_INTRO = 5000;
const DOZE_AFTER_TAP = 8000; // touch screens have no hover, so a tap keeps him awake for a while

/**
 * Rafeeq's character at the desk. On the first visit it fills the screen asleep, wakes up,
 * and is then dragged into its circle at the top of the home page. There it dozes off, and wakes up to type while someone hovers.
 */
export default function DeskBuddy({ intro, motion, onDone }) {
  const root = useRef(null), stage = useRef(null), view = useRef(null), canvas = useRef(null), bubble = useRef(null);
  const player = useRef({ clip: SLEEP, step: 0, left: 0, drawn: "", awake: false });
  const nap = useRef(0);
  const image = useRef(null);
  const wake = useCallback(() => { clearTimeout(nap.current); player.current.awake = true; }, []);
  const sleepIn = useCallback((delay) => {
    clearTimeout(nap.current);
    nap.current = setTimeout(() => {
      const watched = window.matchMedia("(hover: hover)").matches && root.current?.matches(":hover");
      if (!watched) player.current.awake = false;
    }, delay);
  }, []);
  useEffect(() => () => clearTimeout(nap.current), []);
  const [loaded, setLoaded] = useState(false);

  useEffect(() => {
    let live = true;
    const picture = new Image();
    picture.src = sheetUrl;
    picture.decode().catch(() => {}).then(() => { if (live) { image.current = picture; setLoaded(true); } });
    return () => { live = false; };
  }, []);

  // During the intro the character stands in the middle of the screen; these values say how far that is from its circle.
  useLayoutEffect(() => {
    if (!intro) return;
    const element = root.current;
    function measure() {
      const box = element.getBoundingClientRect(), wide = window.innerWidth, high = window.innerHeight;
      const size = Math.min(wide * 0.94, high * 0.86, 720);
      element.style.setProperty("--from-x", `${wide / 2 - box.left - box.width / 2}px`);
      element.style.setProperty("--from-y", `${high * 0.5 - box.top - box.height / 2}px`);
      element.style.setProperty("--from-scale", size / stage.current.offsetWidth);
    }
    window.scrollTo({ top: 0, behavior: "instant" });
    measure();
    window.addEventListener("resize", measure);
    document.documentElement.classList.add("intro-open");
    return () => { window.removeEventListener("resize", measure); document.documentElement.classList.remove("intro-open"); };
  }, [intro]);

  useEffect(() => {
    if (!intro) return;
    window.addEventListener("keydown", onDone);
    return () => { window.removeEventListener("keydown", onDone); wake(); sleepIn(DOZE_AFTER_INTRO); };
  }, [intro, onDone, wake, sleepIn]);

  useEffect(() => {
    if (!loaded) return;
    const context = canvas.current.getContext("2d"), state = player.current;
    function draw(name) {
      if (state.drawn === name) return;
      const index = sheet.names.indexOf(name), x = (index % sheet.columns) * sheet.width, y = Math.floor(index / sheet.columns) * sheet.height;
      context.clearRect(0, 0, sheet.width, sheet.height);
      context.drawImage(image.current, x, y, sheet.width, sheet.height, 0, 0, sheet.width, sheet.height);
      state.drawn = name;
      if (bubble.current) { bubble.current.style.transform = `scale(${breath(name)})`; bubble.current.parentElement.hidden = !breath(name); }
    }
    if (!motion) { state.clip = TYPE; state.step = 0; state.left = 0; draw(STILL); return; }

    let frame = 0, before = performance.now(), owed = 1000 / FPS, dragging = false;
    const running = [];
    function drag() {
      dragging = true;
      const ease = { duration: DRAG_MS, easing: "cubic-bezier(.68, -.16, .2, 1)", fill: "forwards" };
      running.push(view.current.animate([{ clipPath: "circle(150vmax at 50% 50%)" }, { clipPath: "circle(50% at 50% 50%)" }], { ...ease, easing: "cubic-bezier(.6, 0, .15, 1)" }));
      const move = stage.current.animate([{ transform: "translate(var(--from-x), var(--from-y)) scale(var(--from-scale))" }, { transform: "none" }], ease);
      running.push(move);
      move.finished.then(onDone, () => {});
    }
    function tick(now) {
      frame = requestAnimationFrame(tick);
      owed += Math.min(now - before, 250); before = now;
      while (owed >= 1000 / FPS) {
        owed -= 1000 / FPS;
        if (state.left > 0) { state.left -= 1; continue; }
        const { clip } = state, awake = intro || state.awake;
        // A sleeper wakes at once and a typist stops at the next key; the clips in between play to their end.
        if (state.step >= clip.length || (!intro && clip === SLEEP && awake) || (clip === TYPE && !awake)) {
          state.clip = clip === SLEEP ? (awake ? WAKE : SLEEP) : clip === DOZE ? SLEEP : awake ? TYPE : DOZE;
          state.step = 0;
        }
        const [name, held] = state.clip[state.step];
        if (state.clip === WAKE && state.step === DRAG_AT && intro && !dragging) drag();
        draw(name); state.step += 1; state.left = held - 1;
      }
    }
    frame = requestAnimationFrame(tick);
    return () => { cancelAnimationFrame(frame); running.forEach((animation) => animation.cancel()); };
  }, [loaded, motion, intro, onDone]);

  function hello(event) {
    const state = player.current;
    wake();
    if (motion && !intro && state.clip === TYPE) Object.assign(state, { clip: HELLO, step: 0, left: 0 });
    if (event.nativeEvent.pointerType === "touch") sleepIn(DOZE_AFTER_TAP);
  }

  return <div className={intro ? "buddy is-intro" : "buddy"} ref={root}
    onPointerEnter={(event) => { if (event.pointerType !== "touch") wake(); }} onPointerLeave={(event) => { if (event.pointerType !== "touch") sleepIn(DOZE_AFTER); }}
    onFocus={(event) => { if (event.target.matches(":focus-visible")) wake(); }} onBlur={() => sleepIn(DOZE_AFTER)}>
    <div className="buddy-view" ref={view}>
      <button className="buddy-stage" ref={stage} type="button" onClick={intro ? onDone : hello} aria-label={intro ? "Skip the intro" : "Say hi to Rafeeq’s character"}>
        <canvas ref={canvas} width={sheet.width} height={sheet.height} aria-hidden="true" />
        {motion && loaded && <span className="snore" aria-hidden="true"><i className="snore-bubble" ref={bubble} /><b>z</b><b>z</b><b>z</b></span>}
      </button>
      {intro && <button className="buddy-skip" type="button" onClick={onDone}>Skip</button>}
    </div>
  </div>;
}
