const KEY = "logisai_session";
export type UserRole = "admin" | "courier";
export type Session = { user: string; role: UserRole; token: string; expiresAt: number };

type LoginResponse = {
  access_token: string;
  expires_in: number;
  username: string;
  role: UserRole;
};

export async function login(username: string, password: string): Promise<Session | null> {
  const response = await fetch("/api/auth/login", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ username, password }),
  });
  if (response.status === 401) return null;
  if (!response.ok) throw new Error(`Login failed (${response.status}).`);

  const result = (await response.json()) as LoginResponse;
  const session: Session = {
    user: result.username,
    role: result.role,
    token: result.access_token,
    expiresAt: Date.now() + result.expires_in * 1000,
  };
  sessionStorage.setItem(KEY, JSON.stringify(session));
  return session;
}

export function getSession(): Session | null {
  try {
    const session = JSON.parse(sessionStorage.getItem(KEY) ?? "null") as Session | null;
    if (
      !session ||
      typeof session.user !== "string" ||
      !session.token ||
      (session.role !== "admin" && session.role !== "courier") ||
      !Number.isFinite(session.expiresAt) ||
      session.expiresAt <= Date.now()
    ) {
      sessionStorage.removeItem(KEY);
      return null;
    }
    return session;
  } catch {
    sessionStorage.removeItem(KEY);
    return null;
  }
}

export async function logout(): Promise<void> {
  const session = getSession();
  try {
    if (session) {
      await fetch("/api/auth/logout", {
        method: "POST",
        headers: { Authorization: `Bearer ${session.token}` },
      });
    }
  } finally {
    sessionStorage.removeItem(KEY);
  }
}
