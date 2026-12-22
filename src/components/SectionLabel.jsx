export default function SectionLabel({ number, children, aside }) {
  return <div className="section-label"><h2><span>{number}</span>{children}</h2><span className="label-line" aria-hidden="true" />{aside}</div>;
}
