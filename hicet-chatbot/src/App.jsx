import { useState } from "react";
import Login from "./Login.jsx";
import Chat from "./Chat.jsx";

export default function App() {
  const [user, setUser] = useState(() => {
    try { return JSON.parse(sessionStorage.getItem("hicet_user")); } catch { return null; }
  });

  const login = (u) => { sessionStorage.setItem("hicet_user", JSON.stringify(u)); setUser(u); };
  const logout = () => { sessionStorage.removeItem("hicet_user"); setUser(null); };

  return user ? <Chat user={user} onLogout={logout} /> : <Login onLogin={login} />;
}
