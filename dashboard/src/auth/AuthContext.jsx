import { createContext, useContext, useState } from "react";

const AuthContext = createContext(null);

export function AuthProvider({ children }) {
  const [user, setUser] = useState(() => {
    const raw = localStorage.getItem("auth");
    return raw ? JSON.parse(raw) : null;
  });

  const login = (token, role, clinicId) => {
    const u = { token, role, clinicId };
    localStorage.setItem("auth", JSON.stringify(u));
    setUser(u);
  };
  const logout = () => {
    localStorage.removeItem("auth");
    setUser(null);
  };
  return (
    <AuthContext.Provider value={{ user, login, logout }}>
      {children}
    </AuthContext.Provider>
  );
}

export const useAuth = () => useContext(AuthContext);
