import { createContext, useContext, useEffect, useState } from "react";
import * as api from "./api";

const Contexte = createContext(null);
export const useSession = () => useContext(Contexte);

export function SessionProvider({ children }) {
  const [utilisateur, setUtilisateur] = useState(null);
  const [chargement, setChargement] = useState(true);

  useEffect(() => {
    const terminer = () => setUtilisateur(null);
    window.addEventListener("session-terminee", terminer);
    if (api.lireJetons()) {
      api.moi().then(setUtilisateur).catch(terminer).finally(() => setChargement(false));
    } else {
      setChargement(false);
    }
    return () => window.removeEventListener("session-terminee", terminer);
  }, []);

  const connecter = async (identifiant, motDePasse) =>
    setUtilisateur(await api.connexion(identifiant, motDePasse));

  const deconnecter = async () => {
    try {
      await api.deconnexion();
    } catch {
      // Les jetons locaux sont déjà effacés : on quitte l'espace dans tous les cas
    }
    setUtilisateur(null);
  };

  return (
    <Contexte.Provider value={{ utilisateur, chargement, connecter, deconnecter }}>
      {children}
    </Contexte.Provider>
  );
}
