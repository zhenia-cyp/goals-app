import React, { useContext, useEffect, useState } from 'react';
import { Navigate } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import { jwtDecode } from 'jwt-decode';

const ProtectedRoute = ({ children }) => {
  const { token, refreshAccessToken, logout } = useContext(AuthContext);
  const [isLoading, setIsLoading] = useState(true);

  const isTokenExpired = (token) => {
    if (!token) return true;
    try {
      const decoded = jwtDecode(token);
      return decoded.exp < Date.now() / 1000;
    } catch (error) {
      return true;
    }
  };

  useEffect(() => {
    const checkToken = async () => {
      if (!token) {
        setIsLoading(false);
        return;
      }

      if (isTokenExpired(token)) {
        console.log("Access token expired, refreshing...");
        const newToken = await refreshAccessToken();
        if (!newToken) {
          console.log("Refresh token also expired, logging out...");
          logout();
        }
      }

      setIsLoading(false);
    };

    checkToken();
  }, [token]);

  if (isLoading) {
    return <p>Loading...</p>;
  }

  if (!token) {
    return <Navigate to="/signin" replace />;
  }

  return children;
};

export default ProtectedRoute;

