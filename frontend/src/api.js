import axios from "axios";

const CLE = "stage-ucsa-jetons";

export const lireJetons = () => JSON.parse(sessionStorage.getItem(CLE) ?? "null");
export const enregistrerJetons = (jetons) => sessionStorage.setItem(CLE, JSON.stringify(jetons));
export const effacerJetons = () => sessionStorage.removeItem(CLE);

const baseURL = import.meta.env.VITE_API_URL ?? "http://localhost:8000/api";
export const api = axios.create({ baseURL });

api.interceptors.request.use((config) => {
  const jetons = lireJetons();
  if (jetons) config.headers.Authorization = `Bearer ${jetons.access}`;
  return config;
});

// Le jeton d'accès dure quelques minutes : on le renouvelle une fois sur un 401.
let renouvellement = null;

api.interceptors.response.use(undefined, async (erreur) => {
  const { config, response } = erreur;
  const jetons = lireJetons();
  if (response?.status !== 401 || !jetons || config.dejaRejouee) throw erreur;
  try {
    renouvellement ??= axios
      .post(`${baseURL}/auth/rafraichir/`, { refresh: jetons.refresh })
      .finally(() => (renouvellement = null));
    const { data } = await renouvellement;
    enregistrerJetons({ ...jetons, access: data.access });
  } catch {
    effacerJetons();
    window.dispatchEvent(new Event("session-terminee"));
    throw erreur;
  }
  return api({ ...config, dejaRejouee: true });
});

export async function connexion(username, password) {
  effacerJetons();
  const { data } = await api.post("/auth/connexion/", { username, password });
  enregistrerJetons(data);
  return moi();
}

export const moi = async () => (await api.get("/auth/moi/")).data;

export async function deconnexion() {
  try {
    await api.post("/auth/deconnexion/", { refresh: lireJetons()?.refresh });
  } finally {
    effacerJetons();
  }
}

export const listerCampagnes = async () => (await api.get("/campagnes/")).data;
export const creerCampagne = async (campagne) => (await api.post("/campagnes/", campagne)).data;
export const changerEtat = async (id, etat) =>
  (await api.post(`/campagnes/${id}/etat/`, { etat })).data;

export function messageErreur(erreur) {
  const donnees = erreur.response?.data;
  if (!erreur.response) return "Le serveur ne répond pas. Vérifiez que le backend est lancé.";
  if (donnees?.detail) return donnees.detail;
  if (donnees && typeof donnees === "object") return Object.values(donnees).flat().join(" ");
  return "Une erreur est survenue. Réessayez.";
}
