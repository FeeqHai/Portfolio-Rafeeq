import { useCallback, useState } from "react";
import { Link, Navigate, useLocation } from "react-router-dom";
import { ArrowRight, ArrowUpRight, FileText } from "lucide-react";
import Globe from "../components/Globe";
import Intro from "../components/Intro";
import ExperienceTimeline from "../components/ExperienceTimeline";
import Scramble from "../components/Scramble";
import SectionLabel from "../components/SectionLabel";
import { usePreferences } from "../hooks/usePreferences";

function introSeen() {
  try { return sessionStorage.getItem("portfolio:intro") === "seen"; } catch { return false; }
}

export default function Home() {
  const { hash } = useLocation();
  const { motion } = usePreferences();
  const [intro, setIntro] = useState(() => !hash && !introSeen());
  const showIntro = intro && motion;
  const finishIntro = useCallback(() => {
    setIntro(false);
    try { sessionStorage.setItem("portfolio:intro", "seen"); } catch { /* The intro simply plays again. */ }
  }, []);
  if (hash === "#work") return <Navigate to="/projects" replace />; // Older links to the section that used to be here.
  return <div className="page-width home-page">
    {showIntro && <Intro onDone={finishIntro} />}
    <section className={showIntro ? "hero" : "hero is-ready"} aria-labelledby="hero-title">
      <div className="hero-copy">
        <div className="hero-eyebrow mono"><span>RAFEEQ HAIQAL / PORTFOLIO 2026</span><span className="label-line" /></div>
        <h1 id="hero-title" data-cursor="large"><span className="line"><span>Thoughtful code.</span></span> <span className="line"><span>Useful experiences.</span></span></h1>
        <p>Computer science student at UTeM, building practical web and mobile applications.</p>
        <div className="button-row">
          <Link className="button button-primary" to="/projects"><Scramble>Explore work</Scramble> <ArrowRight size={17} /></Link>
          <Link className="button" to="/resume"><Scramble>View resume</Scramble> <FileText size={16} /></Link>
        </div>
      </div>
      <Globe ready={!showIntro} />
    </section>
    <ExperienceTimeline />
    <section className="about-section" id="about" data-section="02|About" aria-label="About">
      <SectionLabel number="02">A little about me</SectionLabel>
      <div className="about-columns"><h3 className="display-heading" data-cursor="large">Curious by nature.<br />Learning by building.</h3><div>
        <p>I’m Rafeeq, a Computer Science student at Universiti Teknikal Malaysia Melaka, specialising in software development and expecting to graduate in 2027.</p>
        <p>My work spans web, mobile and business applications. I’m currently developing the SRS Digital Patrol System for my final year project, and contributed to MasakGramPrompt, a nutrition-analysis dashboard using local language models.</p>
        <div className="text-links"><Link to="/about"><Scramble>More about me</Scramble> <ArrowUpRight size={15} /></Link><Link to="/academic"><Scramble>Education</Scramble> <ArrowUpRight size={15} /></Link><Link to="/experience"><Scramble>Milestones</Scramble> <ArrowUpRight size={15} /></Link></div>
      </div></div>
    </section>
  </div>;
}
