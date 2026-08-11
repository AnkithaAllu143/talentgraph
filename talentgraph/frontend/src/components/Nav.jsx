import { NavLink } from "react-router-dom";

export default function Nav() {
  const links = [
    { to: "/", label: "Overview", end: true },
    { to: "/projects", label: "Projects" },
    { to: "/people", label: "People" },
    { to: "/connections", label: "Connection finder" },
  ];
  return (
    <nav className="nav">
      <div className="nav-brand">
        Talent<span>Graph</span>
      </div>
      <div className="nav-tagline">Staffing, traced through the network.</div>
      {links.map((l) => (
        <NavLink
          key={l.to}
          to={l.to}
          end={l.end}
          className={({ isActive }) => "nav-link" + (isActive ? " active" : "")}
        >
          {l.label}
        </NavLink>
      ))}
    </nav>
  );
}
