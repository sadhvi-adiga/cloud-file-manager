import { Link, useNavigate } from "react-router-dom";

import { useAuth } from "../auth/AuthContext";


function Navbar() {
  const { user, logout } = useAuth();
  const navigate = useNavigate();

  function handleLogout() {
    logout();
    navigate("/login");
  }

  return (
    <nav className="navbar">
      <Link to="/dashboard" className="brand">
        Cloud File Manager
      </Link>

      <div className="navbar-right">
        <span>{user?.full_name || user?.email}</span>

        <button onClick={handleLogout}>
          Logout
        </button>
      </div>
    </nav>
  );
}

export default Navbar;