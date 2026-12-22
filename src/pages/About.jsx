import { ArrowUpRight } from "lucide-react";
import { Link } from "react-router-dom";
import PageHeading from "../components/PageHeading";
import Scramble from "../components/Scramble";
import SectionLabel from "../components/SectionLabel";
import { social } from "../data/portfolio";
import profile from "../assets/shots/profile.webp";
import photography from "../assets/cool-pose.webp";
import style from "../assets/shots/photo-style.webp";
import intern from "../assets/shots/photo-intern.webp";
import gym from "../assets/shots/photo-gym.webp";
import portrait from "../assets/shots/photo-portrait.webp";

const contacts = [
  ["Email", social.email, `mailto:${social.email}`],
  ["Phone", "+60 16-460 5842", "tel:+60164605842"],
  ["Based in", "Selangor, Malaysia"],
  ["GitHub", "FeeqHai", social.github],
  ["LinkedIn", "rafeeq-haiqal", social.linkedin],
];
const photos = [
  [intern, "Work experience", "Rafeeq with a colleague in a computer lab", "wide"],
  [style, "Style", "Rafeeq smiling in a red shirt", "square"],
  [gym, "Hobby", "Rafeeq taking a mirror photo at the gym", "wide"],
  [portrait, "Portrait", "Photo collage about Rafeeq", "square"],
  [photography, "Photography", "Rafeeq posing in front of large red letters", "square"],
];

export default function About() {
  return <div className="page-width standalone-page about-page">
    <PageHeading title="About me" />
    <div className="about-lead">
      <figure className="framed"><img src={profile} alt="Rafeeq Haiqal" width={1100} height={1243} /><figcaption className="mono"><span>Rafeeq Haiqal</span><span>UTeM</span></figcaption></figure>
      <div>
        <p className="about-statement">Hello, I’m Rafeeq. I build web, mobile and business applications.</p>
        <p>I’m a Computer Science student at Universiti Teknikal Malaysia Melaka (UTeM), specialising in software development and expecting to graduate in 2027.</p>
        <p>For my final year project I’m developing the SRS Digital Patrol System with Flutter and PHP. I’ve also worked with React and Firebase, and with Java, Spring Boot and local language models.</p>
        <p>Before UTeM, I completed a Diploma in Information Technology at Politeknik Besut Terengganu and an internship at Universiti Malaysia Kelantan, where I developed the IDEAS website.</p>
        <dl className="contact-list">{contacts.map(([label, value, link]) => <div key={label}><dt>{label}</dt><dd>{link ? <a href={link} {...(link.startsWith("http") ? { target: "_blank", rel: "noreferrer" } : {})}>{value}{link.startsWith("http") && <><ArrowUpRight size={13} /><span className="sr-only"> (opens in new tab)</span></>}</a> : value}</dd></div>)}</dl>
        <div className="button-row"><Link className="button button-primary" to="/resume"><Scramble>View resume</Scramble> <ArrowUpRight size={16} /></Link><Link className="button" to="/academic"><Scramble>Education</Scramble> <ArrowUpRight size={16} /></Link></div>
      </div>
    </div>
    <SectionLabel number="—">In pictures</SectionLabel>
    <div className="photo-strip" role="region" aria-label="Photos" tabIndex={0}>{photos.map(([src, label, alt, shape]) => <figure key={label} className={`is-${shape}`}><img src={src} alt={alt} loading="lazy" /><figcaption className="mono">{label}</figcaption></figure>)}</div>
  </div>;
}
