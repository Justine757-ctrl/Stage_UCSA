import { cleanup, render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { MemoryRouter } from "react-router-dom";
import { afterEach, beforeEach, expect, test, vi } from "vitest";
import App from "../App";
import * as api from "../api";
import { SessionProvider } from "../session";

vi.mock("../api", async (original) => ({
  ...(await original()),
  connexion: vi.fn(), moi: vi.fn(), deconnexion: vi.fn(),
  listerCampagnes: vi.fn(), creerCampagne: vi.fn(), changerEtat: vi.fn(),
}));

const CAMPAGNE = { id: 1, libelle: "Campagne 2027", date_ouverture: "2027-01-15",
  date_cloture: "2027-03-01", etat: "BROUILLON" };

const afficher = (chemin = "/") =>
  render(<MemoryRouter initialEntries={[chemin]}><SessionProvider><App /></SessionProvider></MemoryRouter>);

function sessionOuverte(role) {
  api.enregistrerJetons({ access: "a", refresh: "r" });
  api.moi.mockResolvedValue({ id: 1, username: "test", role });
}

beforeEach(() => { sessionStorage.clear(); vi.clearAllMocks(); });
afterEach(cleanup);

test("un visiteur est renvoyé vers la connexion", async () => {
  afficher("/campagnes");
  expect(await screen.findByRole("button", { name: "Se connecter" })).toBeTruthy();
});

test("CA-US01.1 : la connexion ouvre l'espace du rôle", async () => {
  api.connexion.mockResolvedValue({ id: 1, username: "resp", role: "RESPONSABLE" });
  afficher();
  await userEvent.type(await screen.findByLabelText("Identifiant"), "resp");
  await userEvent.type(screen.getByLabelText("Mot de passe"), "secret");
  await userEvent.click(screen.getByRole("button", { name: "Se connecter" }));
  expect(await screen.findByText("Responsable des stages")).toBeTruthy();
});

test("CA-US01.2 : un refus affiche le message du serveur", async () => {
  api.connexion.mockRejectedValue({ response: { status: 401, data: { detail: "Identifiants incorrects" } } });
  afficher();
  await userEvent.type(await screen.findByLabelText("Identifiant"), "resp");
  await userEvent.type(screen.getByLabelText("Mot de passe"), "faux");
  await userEvent.click(screen.getByRole("button", { name: "Se connecter" }));
  expect((await screen.findByRole("alert")).textContent).toBe("Identifiants incorrects");
});

test("le responsable fait avancer une campagne", async () => {
  sessionOuverte("RESPONSABLE");
  api.listerCampagnes.mockResolvedValueOnce([CAMPAGNE]).mockResolvedValue([{ ...CAMPAGNE, etat: "PLANIFIEE" }]);
  afficher("/campagnes");
  await userEvent.click(await screen.findByRole("button", { name: "Planifier" }));
  expect(api.changerEtat).toHaveBeenCalledWith(1, "PLANIFIEE");
  expect(await screen.findByRole("button", { name: "Ouvrir" })).toBeTruthy();
});

test("un étudiant voit les campagnes sans pouvoir les gérer", async () => {
  sessionOuverte("ETUDIANT");
  api.listerCampagnes.mockResolvedValue([CAMPAGNE]);
  afficher("/campagnes");
  expect(await screen.findByText("Campagne 2027")).toBeTruthy();
  expect(screen.queryByRole("button", { name: "Planifier" })).toBeNull();
  expect(screen.queryByRole("button", { name: "Créer la campagne" })).toBeNull();
});
