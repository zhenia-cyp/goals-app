// frontend/src/components/Navbar.jsx
import React, { useContext } from 'react';
import { Link } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import SignOutButton from './buttons/SignOutButton';

const Navbar = () => {
  const { userInfo, logout } = useContext(AuthContext);

  return (
    <nav className="navbar">
      <div className="navbar__container">
        <div className="navbar__links">
          {userInfo ? (
            <>
              <span className="navbar__user-info">{userInfo.firstname} {userInfo.lastname}</span>
              <Link to="/profile-edit" className="navbar__link">Edit Profile</Link>
            </>
          ) : (
            <Link to="/signin" className="navbar__link">Sign In</Link>
          )}
        </div>
        {userInfo && (
          <div className="navbar__signout">
            <SignOutButton onClick={logout}>Log Out</SignOutButton>
          </div>
        )}
      </div>

    </nav>
  );
};

export default Navbar;

