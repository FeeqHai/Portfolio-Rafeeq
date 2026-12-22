import PageHeading from "../components/PageHeading";
import Timeline from "../components/Timeline";
import { PictureArt } from "../components/TimelineArt";
import innex from "../assets/innexaward.webp";
import tvet from "../assets/shots/photo-tvet.webp";
import pispa from "../assets/pispaGroup.webp";
import polyskills from "../assets/2022- Polyskills.jpeg";
import mpp from "../assets/mpp.jpeg";

const milestones = [
  { id: "innex", title: "Program Innovation Exhibition (INNEX’24)", date: "2024", organisation: "INNEX’24",
    text: "My lecturer, Puan Elis, told me to challenge myself and join the Program Innovation Exhibition 2024.",
    art: <PictureArt images={[[innex, "Award presentation on stage at INNEX’24"]]} /> },
  { id: "tvet", title: "TVET Award", date: "2024", organisation: "Achievement",
    text: "Received recognition for excellence in Technical and Vocational Education.",
    art: <PictureArt images={[[tvet, "Rafeeq holding the TVET award on stage", "50% 45%"]]} /> },
  { id: "pispa", title: "PISPA commissioning", date: "2023", organisation: "Commissioning",
    text: "Three years of training under the Malaysia Civil Defence Force taught me discipline and how to be a team player.",
    art: <PictureArt images={[[pispa, "PISPA commissioning group photo"]]} /> },
  { id: "polyskills", title: "Silver in Polyskills", date: "2022", organisation: "Achievement",
    text: "My first time winning a competition, and a great experience.",
    art: <PictureArt images={[[polyskills, "Polyskills 2022 silver medal certificate", "50% 50%"]]} /> },
  { id: "mpp", title: "MPP", date: "2022", organisation: "Leadership",
    text: "A team-building experience that taught me how to lead and manage a team effectively.",
    art: <PictureArt images={[[mpp, "MPP members posing together", "50% 40%"]]} /> },
];

export default function Experience() {
  return <div className="page-width standalone-page"><PageHeading title="Milestones">Competitions, awards and leadership along the way.</PageHeading><Timeline entries={milestones} headingLevel="h2" /></div>;
}
