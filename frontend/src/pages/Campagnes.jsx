import { useEffect, useState } from "react";
import { changerEtat, creerCampagne, listerCampagnes, messageErreur } from "../api";
import { useSession } from "../session";

const ETATS = {
  BROUILLON: { libelle: "Brouillon", suivant: "PLANIFIEE", action: "Planifier" },
  PLANIFIEE: { libelle: "Planifiée", suivant: "OUVERTE", action: "Ouvrir" },
  OUVERTE: { libelle: "Ouverte", suivant: "FERMEE", action: "Fermer" },
  FERMEE: { libelle: "Fermée", suivant: "ARCHIVEE", action: "Archiver" },
  ARCHIVEE: { libelle: "Archivée" },
};

const dateFr = (iso) => iso.split("-").reverse().join("/");

export default function Campagnes() {
  const { utilisateur } = useSession();
  const responsable = utilisateur.role === "RESPONSABLE";
  const [campagnes, setCampagnes] = useState(null);
  const [erreur, setErreur] = useState("");

  useEffect(() => {
    listerCampagnes().then(setCampagnes).catch((e) => setErreur(messageErreur(e)));
  }, []);

  // Le serveur reste seul juge des règles : on affiche son message en cas de refus
  async function executer(operation) {
    setErreur("");
    try {
      await operation();
      setCampagnes(await listerCampagnes());
      return true;
    } catch (e) {
      setErreur(messageErreur(e));
      return false;
    }
  }

  async function creer(e) {
    e.preventDefault();
    const formulaire = e.currentTarget;
    const donnees = Object.fromEntries(new FormData(formulaire));
    if (await executer(() => creerCampagne(donnees))) formulaire.reset();
  }

  return (
    <>
      <h1>Campagnes de stage</h1>
      {responsable && (
        <form className="carte ligne" onSubmit={creer}>
          <label>Libellé<input name="libelle" maxLength={150} required /></label>
          <label>Ouverture<input name="date_ouverture" type="date" required /></label>
          <label>Clôture<input name="date_cloture" type="date" required /></label>
          <button>Créer la campagne</button>
        </form>
      )}
      {erreur && <p role="alert" className="erreur">{erreur}</p>}
      {!campagnes && !erreur && <p>Chargement…</p>}
      {campagnes?.length === 0 && <p>Aucune campagne pour le moment.</p>}
      {campagnes?.length > 0 && (
        <div className="defilement">
          <table>
            <thead>
              <tr>
                <th>Libellé</th><th>Ouverture</th><th>Clôture</th><th>État</th>
                {responsable && <th>Action</th>}
              </tr>
            </thead>
            <tbody>
              {campagnes.map((c) => {
                const etat = ETATS[c.etat];
                return (
                  <tr key={c.id}>
                    <td>{c.libelle}</td>
                    <td>{dateFr(c.date_ouverture)}</td>
                    <td>{dateFr(c.date_cloture)}</td>
                    <td><span className={`etat ${c.etat.toLowerCase()}`}>{etat.libelle}</span></td>
                    {responsable && (
                      <td>
                        {etat.suivant && (
                          <button
                            className="secondaire"
                            onClick={() => executer(() => changerEtat(c.id, etat.suivant))}
                          >
                            {etat.action}
                          </button>
                        )}
                      </td>
                    )}
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>
      )}
    </>
  );
}
