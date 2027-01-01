export const authModes = ["login", "register", "forgot", "reset"] as const;
export type AuthMode = (typeof authModes)[number];

export type FormState = {
  error?: string;
  success?: string;
};

export function isAuthMode(value: string): value is AuthMode {
  return authModes.some((mode) => mode === value);
}

export function isSameOrigin(origin: string | null, configuredOrigin: string) {
  return origin === configuredOrigin;
}

export function validateFields(mode: AuthMode, data: FormData) {
  const rawEmail = data.get("email");
  const email = typeof rawEmail === "string" ? rawEmail.trim() : "";
  const password = data.get("password");
  if (mode !== "reset" && (email.length > 254 || !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(email))) {
    return { error: "Enter a valid email address." } as const;
  }
  if (mode === "forgot") return { email, password: "" } as const;
  if (typeof password !== "string" || password.length < (mode === "login" ? 1 : 8) ||
      new TextEncoder().encode(password).length > 72) {
    return { error: mode === "login" ? "Enter your password." : "Use at least 8 characters and at most 72 bytes." } as const;
  }
  return { email, password } as const;
}

/** Allow resuming only an existing protected classroom lesson route after sign-in. */
export function classroomReturnPath(value: unknown): string | undefined {
  if (value === "/exams/mock") return value;
  return typeof value === "string" &&
    /^\/classroom\/[a-f0-9]{8}(?:-[a-f0-9]{4}){3}-[a-f0-9]{12}$/i.test(value) &&
    value.length === 47 ? value : undefined;
}
