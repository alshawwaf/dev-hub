import React, { createContext, useContext, useState, useEffect } from 'react';
import api from '../services/api';

interface User {
  id: number;
  email: string;
  is_admin: boolean;
  /** present when the backend includes it in the login payload */
  created_at?: string;
}

interface AuthContextType {
  user: User | null;
  login: (token: string, userData: User) => void;
  logout: () => void;
  isLoading: boolean;
}

// Renew the session cookie well within its lifetime (8 h, backend/sso.py).
const SESSION_RENEW_MS = 60 * 60 * 1000;

// Sets the cookie that opens the /embed proxy and the apps behind the hub's sign-in.
// Best-effort: an expired token is handled by the 401 interceptor in api.ts.
const renewSession = () => api.post('auth/session', null, { timeout: 5000 }).catch(() => {});

const AuthContext = createContext<AuthContextType | undefined>(undefined);

export const AuthProvider: React.FC<{ children: React.ReactNode }> = ({ children }) => {
  const [user, setUser] = useState<User | null>(null);
  const [isLoading, setIsLoading] = useState(true);

  useEffect(() => {
    const storedUser = localStorage.getItem('user');
    let renewing: Promise<unknown> = Promise.resolve();
    if (storedUser && storedUser !== "undefined") {
      try {
        setUser(JSON.parse(storedUser));
        // Before the desktop shows, so the first window already has the cookie.
        renewing = renewSession();
      } catch (e) {
        console.error("Failed to parse user from localStorage:", e);
        localStorage.removeItem('user');
        localStorage.removeItem('token');
      }
    }
    renewing.finally(() => setIsLoading(false));
  }, []);

  useEffect(() => {
    if (!user) return;
    const t = window.setInterval(renewSession, SESSION_RENEW_MS);
    return () => window.clearInterval(t);
  }, [user]);

  const login = (token: string, userData: User) => {
    localStorage.setItem('token', token);
    localStorage.setItem('user', JSON.stringify(userData));
    setUser(userData);
  };

  const logout = () => {
    api.post('auth/logout').catch(() => {}); // clears the HttpOnly session cookie
    localStorage.removeItem('token');
    localStorage.removeItem('user');
    setUser(null);
  };

  return (
    <AuthContext.Provider value={{ user, login, logout, isLoading }}>
      {children}
    </AuthContext.Provider>
  );
};

export const useAuth = () => {
  const context = useContext(AuthContext);
  if (context === undefined) {
    throw new Error('useAuth must be used within an AuthProvider');
  }
  return context;
};
