import React from 'react';
import { BrowserRouter } from 'react-router-dom';
import { AuthProvider } from './context/AuthContext';
import './styles/main.scss'; // Corrected import for main.scss
import Routes from './router/Routes.jsx'; // Corrected import for Routes

function App() {
  return (
    <BrowserRouter>
      <AuthProvider>
          <div className="app">
            <Routes />
          </div>
      </AuthProvider>
    </BrowserRouter>
  );
}

export default App;
