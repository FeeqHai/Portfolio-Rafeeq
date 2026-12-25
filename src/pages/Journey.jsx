import { Link } from "react-router-dom";
import { ArrowUpRight } from "lucide-react";
import ExperienceTimeline from "../components/ExperienceTimeline";
import PageHeading from "../components/PageHeading";
import Scramble from "../components/Scramble";
import SectionLabel from "../components/SectionLabel";
import Timeline from "../components/Timeline";
import { education } from "../data/education";

export default function Journey() {
  return <div className="page-width standalone-page journey-page">
    <PageHeading title="Experience & Education">Where I have worked, and where I learned to do it.</PageHeading>
    <ExperienceTimeline />
    <section id="education" data-section="02|Education" aria-label="Education">
      <SectionLabel number="02">Education</SectionLabel>
      <Timeline entries={education} />
    </section>
    <div className="text-links"><Link to="/experience"><Scramble>Awards and milestones</Scramble> <ArrowUpRight size={15} /></Link></div>
  </div>;
}
