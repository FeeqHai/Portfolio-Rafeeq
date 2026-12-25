import { useState } from "react";
import PageHeading from "../components/PageHeading";
import PopCat from "../components/PopCat";
import { usePreferences } from "../hooks/usePreferences";
import natural from "../assets/buddy/natural.mp4";
import sulk from "../assets/buddy/sulk.mp4";
import happy from "../assets/buddy/happy.mp4";
import angry from "../assets/buddy/angry.mp4";
import dilly from "../assets/buddy/dilly.mp4";

const clips = [["Happy", happy], ["Sulking", sulk], ["Angry", angry], ["Dilly-dallying", dilly], ["Just standing", natural]];

export default function Playground() {
  const { motion } = usePreferences();
  const [count, setCount] = useState(0);
  const [isOpen, setOpen] = useState(false);
  function press() { if (!isOpen) { setOpen(true); setCount(count + 1); } }
  function release() { setOpen(false); }
  return <div className="page-width standalone-page">
    <PageHeading title="Playground">Things I made for fun.</PageHeading>
    <ul className="play-grid">
      <li><button type="button" className="play-pop" onPointerDown={press} onPointerUp={release} onPointerLeave={release} onPointerCancel={release} onBlur={release}
        onKeyDown={(event) => { if (event.key === " " || event.key === "Enter") { event.preventDefault(); press(); } }} onKeyUp={release} aria-label="Pop">
        <PopCat isOpen={isOpen} /><span className="play-count" aria-live="polite">{count === 0 ? "Click me" : count}</span>
      </button></li>
      {clips.map(([name, source]) => <li key={name}><figure>
        <video src={source} autoPlay={motion} controls={!motion} loop muted playsInline preload="metadata" width="480" height="560" aria-label={`${name}: a short clip of my character`} /><figcaption className="mono">{name}</figcaption>
      </figure></li>)}
    </ul>
  </div>;
}
