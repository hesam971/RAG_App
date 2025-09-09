import { BrowserRouter, Routes, Route, Navigate } from "react-router";
import Register from "./pages/Register.tsx";
import Login from "./pages/Login.tsx";
import Dashboard from "./pages/Dashboard.tsx";
import { useEffect, useState } from "react";

function App() {
  const [token, setToken] = useState<boolean>(false);

  useEffect(() => {
    const currentToken = localStorage.getItem("access_token");
    setToken(!!currentToken);
  }, []);

  return (
    <BrowserRouter>
      <Routes>
        {/* Public routes */}
        <Route
          path="/"
          element={token ? <Navigate to="/dashboard" /> : <Register />}
        />
        <Route
          path="/login"
          element={token ? <Navigate to="/dashboard" /> : <Login setToken={setToken} />}
        />

        {/* Protected route */}
        <Route
          path="/dashboard"
          element={token ? <Dashboard setToken={setToken} /> : <Navigate to="/" />}
        />
      </Routes>
    </BrowserRouter>
  );
}

export default App;
