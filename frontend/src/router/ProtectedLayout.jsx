// src/components/layouts/ProtectedLayout.jsx
import React from 'react';
import { Outlet } from 'react-router-dom';
import Navbar from '../components/Navbar';

const ProtectedLayout = () => {
  return (
    <div className="protected-layout">
      <Navbar />
      <div className="protected-content">
        <Outlet /> {/* This will load the protected routes such as Dashboard */}
      </div>
    </div>
  );
};

export default ProtectedLayout;

