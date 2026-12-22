import { experiences } from "../data/portfolio";
import ideas from "../assets/ideasWeli.webp";
import SectionLabel from "./SectionLabel";
import Timeline from "./Timeline";
import { PictureArt, WorkflowArt } from "./TimelineArt";

const art = {
  freelance: <WorkflowArt />,
  internship: <PictureArt images={[[ideas, "Home page of the IDEAS e-business training website", "50% 0"]]} />,
};
const entries = experiences.map((entry) => ({ ...entry, art: art[entry.id] }));

export default function ExperienceTimeline() {
  return <section className="experience-section" id="experience" data-section="01|Experience" aria-label="Experience">
    <SectionLabel number="01">Experience</SectionLabel>
    <Timeline entries={entries} />
  </section>;
}
