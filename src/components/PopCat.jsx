import shut from "../assets/buddy/pop-shut.webp";
import open from "../assets/buddy/pop-open.webp";

/** The popcat faces. The mouth opens on hover, or whenever `isOpen` says so. */
export default function PopCat({ isOpen }) {
  return <span className="popcat" data-open={isOpen} aria-hidden="true"><img src={shut} alt="" width="540" height="540" draggable={false} /><img src={open} alt="" width="540" height="540" draggable={false} /></span>;
}
