export default function PageHeading({ title, children }) {
  return <header className="page-heading"><h1 className="page-title" data-cursor="large">{title}</h1>{children && <p>{children}</p>}</header>;
}
