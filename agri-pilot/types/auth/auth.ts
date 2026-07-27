export type AuthUser = {
  id?: string;
  full_name: string;
  email: string;
  phone?: string;
  location?: string;
  preferred_language?: string;
};

export type AuthTokenResponse = {
  access_token: string;
  token_type: string;
};

export type AuthSession = AuthTokenResponse & {
  user: AuthUser;
};

export type LoginPayload = {
  email: string;
  password: string;
};

export type RegisterPayload = {
  full_name: string;
  email: string;
  password: string;
  phone?: string;
  location?: string;
  preferred_language?: string;
};
