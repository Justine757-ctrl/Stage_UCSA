import { Navigate, NavLink, Outlet, Route, Routes } from "react-router-dom";
import { useSession } from "./session";
import Campagnes from "./pages/Campagnes";
import Connexion from "./pages/Connexion";
import TableauDeBord from "./pages/TableauDeBord";

function EspaceConnecte() {
  const { utilisateur, chargement, deconnecter } = useSession();
  if (chargement) return <p className="contenu">Chargement…</p>;
  if (!utilisateur) return <Navigate to="/connexion" replace />;
  return (
    <>
      <header className="entete">
        <strong>STAGE-UCSA</strong>
        <nav>
          <NavLink to="/" end>Tableau de bord</NavLink>
          <NavLink to="/campagnes">Campagnes</NavLink>
        </nav>
        <span className="identite">{utilisateur.username}</span>
        <button className="secondaire" onClick={deconnecter}>Se déconnecter</button>
      </header>
      <main className="contenu"><Outlet /></main>
    </>
  );
}

export default function App() {
  return (
    <Routes>
      <Route path="/connexion" element={<Connexion />} />
      <Route element={<EspaceConnecte />}>
        <Route index element={<TableauDeBord />} />
        <Route path="/campagnes" element={<Campagnes />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  );
}
