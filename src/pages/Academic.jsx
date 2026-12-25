import PageHeading from "../components/PageHeading";
import Timeline from "../components/Timeline";
import { education } from "../data/education";

export default function Academic() {
  return <div className="page-width standalone-page"><PageHeading title="Education">From school to software development at UTeM.</PageHeading><Timeline entries={education} headingLevel="h2" /></div>;
}
