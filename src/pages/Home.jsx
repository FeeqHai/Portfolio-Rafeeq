import { useCallback, useRef, useState } from "react";
import { Navigate, useLocation } from "react-router-dom";
import { X } from "lucide-react";
import Room from "../components/Room";
import { usePreferences } from "../hooks/usePreferences";
import street from "../assets/room/street.jpg";

const moved = { "#work": "/projects", "#experience": "/journey", "#about": "/about" }; // Older links to sections that used to be here.

let introPlayed = false; // Plays once each time the site is loaded, not when coming back from another page.

export default function Home() {
  const { hash } = useLocation();
  const { motion } = usePreferences();
  const [intro, setIntro] = useState(() => !introPlayed);
  const outside = useRef(null);
  const finishIntro = useCallback(() => {
    setIntro(false);
    introPlayed = true;
  }, []);
  if (moved[hash]) return <Navigate to={moved[hash]} replace />;
  return <div className="room-page">
    <h1 className="sr-only">Rafeeq Haiqal, a software developer and a nerd, gymrat and learner</h1>
    <Room intro={intro} motion={motion} onAwake={finishIntro} onOutside={() => outside.current.showModal()} />
    <p className="room-hint" aria-hidden="true">Swipe to look around</p>
    <dialog ref={outside} className="room-outside" aria-labelledby="outside-title" onClick={(event) => { if (event.target === event.currentTarget) event.currentTarget.close(); }}>
      <img src={street} width="1600" height="900" alt="A street at sunset where each building is one of Rafeeq’s projects" />
      <div><h2 id="outside-title">The street isn’t open yet</h2><p>Soon you’ll walk along here, and every building will be a project.</p></div>
      <button type="button" className="icon-button" aria-label="Close" onClick={() => outside.current.close()}><X size={21} /></button>
    </dialog>
  </div>;
}
