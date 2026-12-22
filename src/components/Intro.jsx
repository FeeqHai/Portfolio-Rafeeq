import { useEffect } from "react";
import Clock from "./Clock";
import Scramble from "./Scramble";

/** A small name-and-clock block that opens outward and becomes the page frame. */
export default function Intro({ onDone }) {
  useEffect(() => {
    const timer = setTimeout(onDone, 1750);
    window.addEventListener("keydown", onDone);
    return () => { clearTimeout(timer); window.removeEventListener("keydown", onDone); };
  }, [onDone]);
  return <div className="intro-screen">
    <div className="intro-row intro-top"><span>» RAFEEQ HAIQAL</span><i /><Clock /></div>
    <div className="intro-row intro-bottom"><span>00</span><i /><span>PORTFOLIO 2026</span></div>
    <button className="intro-skip" onClick={onDone}><Scramble>Skip intro</Scramble></button>
  </div>;
}
