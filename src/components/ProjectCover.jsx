import inspection from "../assets/covers/inspection.webp";
import inspectionSmall from "../assets/covers/inspection-small.webp";
import masakgram from "../assets/covers/masakgram.webp";
import masakgramSmall from "../assets/covers/masakgram-small.webp";
import ideas from "../assets/covers/ideas.webp";
import ideasSmall from "../assets/covers/ideas-small.webp";
import srs from "../assets/covers/srs.webp";
import srsSmall from "../assets/covers/srs-small.webp";
import food from "../assets/covers/food.webp";
import foodSmall from "../assets/covers/food-small.webp";

const covers = {
  inspection: [inspection, inspectionSmall],
  masakgram: [masakgram, masakgramSmall],
  ideas: [ideas, ideasSmall],
  "srs-patrol": [srs, srsSmall],
  food: [food, foodSmall],
};

/** Rendered product shot for one project. The devices are 3D models; every screen on them is a real screenshot. */
export default function ProjectCover({ id, sizes = "(min-width: 900px) 72vw, 100vw", loading = "lazy" }) {
  const [large, small] = covers[id];
  return <img className="cover-art" src={large} srcSet={`${small} 800w, ${large} 2064w`} sizes={sizes} width="2064" height="1200" loading={loading} decoding="async" alt="" draggable={false} />;
}
