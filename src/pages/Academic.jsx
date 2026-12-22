import PageHeading from "../components/PageHeading";
import Timeline from "../components/Timeline";
import { PictureArt } from "../components/TimelineArt";
import faculty from "../assets/FTMK.webp";
import budi from "../assets/shots/photo-budi.webp";
import seoul from "../assets/shots/photo-seoul.webp";
import polytechnic from "../assets/PBT.webp";
import tvet from "../assets/shots/photo-tvet.webp";
import graduation from "../assets/shots/photo-poli.webp";
import school from "../assets/smkzainab2.webp";
import schoolDays from "../assets/smkIMG.webp";
import schoolFriends from "../assets/smkIMG2.webp";

const education = [
  { id: "utem", title: "Universiti Teknikal Malaysia Melaka (UTeM)", date: "2024 — Present", organisation: "Current CGPA 3.60",
    text: "Bachelor of Computer Science (Software Development) with Honours",
    detail: "This is where my journey in software engineering truly began. At UTeM, I’ve been diving deep into programming, web development and building real-world applications.",
    art: <PictureArt images={[[faculty, "Faculty building at UTeM"], [budi, "Rafeeq receiving a Budi Penyayang certificate"], [seoul, "Rafeeq in traditional blue robes", "50% 32%"]]} /> },
  { id: "polytechnic", title: "Politeknik Besut Terengganu", date: "2020 — 2024", organisation: "CGPA 3.92",
    text: "Diploma in Information Technology (Digital Technology)",
    detail: "Completing the diploma with distinction built the foundation for my analytical thinking.",
    art: <PictureArt images={[[polytechnic, "Politeknik Besut Terengganu campus"], [tvet, "Rafeeq holding the TVET award on stage", "50% 40%"], [graduation, "Rafeeq in front of a polytechnic backdrop", "50% 28%"]]} /> },
  { id: "school", title: "SMK Zainab 2", date: "2016 — 2020", organisation: "2 A-, 2 B+, 2 B, 1 C+, 1 D, 1 E",
    text: "Sijil Pelajaran Malaysia (SPM)",
    detail: "Five formative years that shaped who I am today, from discovering my passion for computers to the Science and Technology Stream.",
    art: <PictureArt images={[[school, "SMK Zainab 2"], [schoolDays, "Rafeeq on the school steps", "50% 20%"], [schoolFriends, "With school friends", "50% 30%"]]} /> },
];

export default function Academic() {
  return <div className="page-width standalone-page"><PageHeading title="Education">From school to software development at UTeM.</PageHeading><Timeline entries={education} headingLevel="h2" /></div>;
}
