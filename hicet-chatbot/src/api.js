const API_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

// Calls FastAPI POST /chat  ->  body: { user_message }, returns a plain string
export async function sendMessage(text) {
  const res = await fetch(`${API_URL}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ user_message: text }),
  });
  if (!res.ok) throw new Error(`Server error (${res.status})`);
  const data = await res.json();
  return typeof data === "string" ? data : JSON.stringify(data);
}

// Student: only digits before @hicet.ac.in      e.g. 21104012@hicet.ac.in
// Staff:   letters (mixed with digits) before   e.g. rajesh23@hicet.ac.in
export function detectRole(email) {
  const m = email.trim().toLowerCase().match(/^([a-z0-9._-]+)@hicet\.ac\.in$/);
  if (!m) return null;
  const id = m[1];
  if (/^\d+$/.test(id)) return "student";
  if (/[a-z]/.test(id)) return "staff";
  return null;
}

// Reads the Google ID token (JWT) payload: email, name, hd, email_verified
export function decodeJwt(token) {
  const b64 = token.split(".")[1].replace(/-/g, "+").replace(/_/g, "/");
  const json = decodeURIComponent(
    atob(b64).split("").map((c) => "%" + c.charCodeAt(0).toString(16).padStart(2, "0")).join("")
  );
  return JSON.parse(json);
}
