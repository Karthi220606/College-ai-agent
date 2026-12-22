import { useEffect, useRef, useState } from "react";
import { detectRole, decodeJwt } from "./api.js";

const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID;

const SECTIONS = {
  student: {
    title: "Student sign in",
    hint: "Use your roll number, e.g. 21104012@hicet.ac.in",
    placeholder: "21104012@hicet.ac.in",
  },
  staff: {
    title: "Staff sign in",
    hint: "Use your staff ID with letters and numbers, e.g. rajesh23@hicet.ac.in",
    placeholder: "rajesh23@hicet.ac.in",
  },
};

export default function Login({ onLogin }) {
  const [section, setSection] = useState("student");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const googleBox = useRef(null);
  const sectionRef = useRef(section);
  sectionRef.current = section;

  // Google sign-in: same section rules as the email form
  const onGoogle = (resp) => {
    try {
      const p = decodeJwt(resp.credential);
      const role = detectRole(p.email || "");
      if (!p.email_verified || !role) return setError("Use your @hicet.ac.in Google account.");
      if (role !== sectionRef.current) {
        return setError(
          role === "student"
            ? "This Google account is a student account. Switch to the Student section."
            : "This Google account is a staff account. Switch to the Staff section."
        );
      }
      onLogin({ email: p.email.toLowerCase(), role, name: p.given_name || p.email.split("@")[0], google: true });
    } catch { setError("Google sign-in failed. Try again."); }
  };

  useEffect(() => {
    if (!GOOGLE_CLIENT_ID || GOOGLE_CLIENT_ID.startsWith("PASTE") || !window.google || !googleBox.current) return;
    window.google.accounts.id.initialize({ client_id: GOOGLE_CLIENT_ID, callback: onGoogle, hd: "hicet.ac.in" });
    googleBox.current.innerHTML = "";
    window.google.accounts.id.renderButton(googleBox.current, {
      theme: "outline", size: "large", text: "continue_with", shape: "rectangular", width: 380,
    });
  }, [section]);

  const googleReady = GOOGLE_CLIENT_ID && !GOOGLE_CLIENT_ID.startsWith("PASTE");

  const switchSection = (s) => { setSection(s); setError(""); setEmail(""); setPassword(""); };

  const submit = (e) => {
    e.preventDefault();
    const role = detectRole(email);
    if (!role) return setError("Enter a valid @hicet.ac.in email address.");
    if (role !== section) {
      return setError(
        role === "student"
          ? "This is a student email. Switch to the Student section to sign in."
          : "This is a staff email. Switch to the Staff section to sign in."
      );
    }
    if (password.length < 4) return setError("Enter your password (at least 4 characters).");
    onLogin({ email: email.trim().toLowerCase(), role, name: email.split("@")[0] });
  };

  return (
    <main className="login">
      <aside className="login-brand">
        <div className="crest" aria-hidden="true">H</div>
        <h1>Hindusthan College of Engineering and Technology</h1>
        <p className="tag">Campus Assistant</p>
        <p className="blurb">
          Ask about classes, attendance, assignments, canteen prices and walking
          directions around the Coimbatore campus.
        </p>
      </aside>

      <section className="login-panel">
        <div className="tabs" role="tablist" aria-label="Sign in as">
          {Object.keys(SECTIONS).map((s) => (
            <button key={s} role="tab" aria-selected={section === s}
              className={section === s ? "tab active" : "tab"} onClick={() => switchSection(s)}>
              {s === "student" ? "Student" : "Staff"}
            </button>
          ))}
        </div>

        <form onSubmit={submit} noValidate>
          <h2>{SECTIONS[section].title}</h2>
          <p className="hint">{SECTIONS[section].hint}</p>

          <label htmlFor="email">College email</label>
          <input id="email" type="email" autoComplete="username" value={email}
            placeholder={SECTIONS[section].placeholder}
            onChange={(e) => { setEmail(e.target.value); setError(""); }} />

          <label htmlFor="pw">Password</label>
          <input id="pw" type="password" autoComplete="current-password" value={password}
            onChange={(e) => { setPassword(e.target.value); setError(""); }} />

          {error && <p className="error" role="alert">{error}</p>}

          <button className="primary" type="submit">
            {section === "student" ? "Sign in as student" : "Sign in as staff"}
          </button>

          <div className="divider"><span>or</span></div>

          {googleReady ? (
            <div className="google-box" ref={googleBox} aria-label={`Continue with Google as ${section}`} />
          ) : (
            <p className="hint">Google sign-in is not set up yet. Add your Google client ID to the .env file.</p>
          )}
          <p className="hint center">
            {section === "student" ? "Student" : "Staff"} Google accounts only (@hicet.ac.in)
          </p>
        </form>
      </section>
    </main>
  );
}
