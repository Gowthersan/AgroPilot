export type ApiErrorDetails = Record<string, unknown> | unknown[] | string;

export class ApiError extends Error {
  constructor(
    message: string,
    public readonly status: number,
    public readonly path: string,
    public readonly details?: ApiErrorDetails,
    public readonly durationMs?: number,
    public readonly requestId?: string,
  ) {
    super(message);
    this.name = "ApiError";
  }
}

export type ApiErrorCopy = {
  message: string;
  action: string;
};

export function getApiErrorCopy(error: unknown, context?: "assistant" | "crop" | "login"): ApiErrorCopy {
  const status = error instanceof ApiError ? error.status : 0;

  if (status === 401 && context === "login") {
    return { message: "Email ou mot de passe incorrect.", action: "Reessayer" };
  }

  if (status === 401) {
    return { message: "Session expiree. Connecte-toi a nouveau.", action: "Se reconnecter" };
  }

  if (status === 404 && context === "crop") {
    return { message: "Culture introuvable. Recharge la liste des cultures.", action: "Recharger les cultures" };
  }

  if (status === 422) {
    return { message: "Certaines informations sont invalides.", action: "Verifier les informations" };
  }

  if (status === 502) {
    if (context === "assistant") {
      return { message: "L'assistant IA n'a pas pu répondre.", action: "Renvoyer le message" };
    }
    return { message: "Le modele n'a pas retourne de prediction. Essaie une photo plus nette.", action: "Changer la photo" };
  }

  if (status === 503 && context === "assistant") {
    return { message: "L'assistant IA est temporairement indisponible.", action: "Réessayer" };
  }

  if (status === 500) {
    return { message: "Erreur serveur temporaire. Reessaie dans un instant.", action: "Reessayer" };
  }

  return { message: "Connexion indisponible. Verifie Internet puis reessaie.", action: "Reessayer" };
}
