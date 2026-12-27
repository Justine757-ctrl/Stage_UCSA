import { Link } from "react-router-dom";
import { useSession } from "../session";

const ROLES = {
  ETUDIANT: "Étudiant",
  RESPONSABLE: "Responsable des stages",
  ENTREPRISE: "Représentant d'entreprise",
  TUTEUR: "Tuteur en entreprise",
  ENCADREUR: "Encadreur académique",
  ADMIN: "Administrateur système",
};

export default function TableauDeBord() {
  const { utilisateur } = useSession();
  return (
    <>
      <h1>Tableau de bord</h1>
      <p>Espace : <strong>{ROLES[utilisateur.role] ?? utilisateur.role}</strong></p>
      <p>
        <Link to="/campagnes">
          {utilisateur.role === "RESPONSABLE" ? "Gérer les campagnes" : "Voir les campagnes"}
        </Link>
      </p>
    </>
  );
}
