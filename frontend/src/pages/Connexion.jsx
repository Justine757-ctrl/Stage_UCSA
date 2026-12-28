import { useState } from "react";
import { Navigate } from "react-router-dom";
import { messageErreur } from "../api";
import { useSession } from "../session";

export default function Connexion() {
  const { utilisateur, connecter } = useSession();
  const [erreur, setErreur] = useState("");
  const [envoi, setEnvoi] = useState(false);
  if (utilisateur) return <Navigate to="/" replace />;

  async function soumettre(e) {
    e.preventDefault();
    const champs = new FormData(e.currentTarget);
    setErreur("");
    setEnvoi(true);
    try {
      await connecter(champs.get("identifiant"), champs.get("motDePasse"));
    } catch (err) {
      setErreur(messageErreur(err));
      setEnvoi(false);
    }
  }

  return (
    <main className="connexion">
      <form className="carte" onSubmit={soumettre}>
        <h1>STAGE-UCSA</h1>
        <p>Connectez-vous pour accéder à votre espace.</p>
        <label>Identifiant<input name="identifiant" autoComplete="username" required /></label>
        <label>
          Mot de passe
          <input name="motDePasse" type="password" autoComplete="current-password" required />
        </label>
        {erreur && <p role="alert" className="erreur">{erreur}</p>}
        <button disabled={envoi}>{envoi ? "Connexion…" : "Se connecter"}</button>
      </form>
    </main>
  );
}
