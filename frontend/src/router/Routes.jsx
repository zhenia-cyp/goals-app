import React, { useContext } from 'react';
import { Routes, Route } from 'react-router-dom';
import { AuthContext } from '../context/AuthContext';
import Signin from '../pages/auth/Signin';
import Signup from '../pages/auth/Signup';
import Signups from '../pages/auth/Signups';
import EmailVerification from '../pages/auth/EmailVerification';
import PasswordResetRequest from '../pages/auth/PasswordResetRequest';
import PasswordResetForm from '../pages/auth/PasswordResetForm';
import ProtectedLayout from './ProtectedLayout'; 
import ProtectedRoute from './ProtectedRoute';
import UserProfileEdit from '../pages/auth/UserProfileEdit';
import UserPasswordEdit from '../pages/auth/UserPasswordEdit';
import AccountDeleteForm from '../pages/auth/AccountDeleteForm';
import OAuthSuccess from "../pages/auth/OAuthSuccess.jsx";
import CreateGoalPage from "../pages/CreateGoalPage.jsx";
import SelectDayPage from "../pages/SelectDayPage.jsx";
import WeekdaySelectorPage from "../pages/WeekdaySelectorPage.jsx";
import SchedulePage from "../pages/SchedulePage.jsx";
import GoalPage from "../pages/GoalPage.jsx";



const AppRoutes = () => {
  const { token } = useContext(AuthContext);

  return (
    <Routes>
      {/* Public routes */}
      <Route path="/signin" element={<Signin />} />
      <Route path="/signup" element={<Signup />} />
      <Route path="/signups" element={<Signups />} />
      <Route path="/verify-email" element={<EmailVerification />} />
      <Route path="/password-reset" element={<PasswordResetRequest />} />
      <Route path="/password-reset-form" element={<PasswordResetForm />} />
      <Route path="/oauth-success" element={<OAuthSuccess/>} />

      {/* Protected routes */}
      <Route element={<ProtectedLayout />}> {/* Wrap protected routes with ProtectedLayout */}
        <Route path="/" element={
          <ProtectedRoute>
            <CreateGoalPage />
          </ProtectedRoute>
        } />

         <Route path="/select/day" element={
          <ProtectedRoute>
            <SelectDayPage />
          </ProtectedRoute>
        } />
         <Route path="/select/days" element={
          <ProtectedRoute>
            <WeekdaySelectorPage />
          </ProtectedRoute>
        } />
         <Route path="/schedule/days" element={
          <ProtectedRoute>
            <SchedulePage />
          </ProtectedRoute>
        } />
        <Route path="/goals" element={
          <ProtectedRoute>
            <GoalPage />
          </ProtectedRoute>
        } />
        <Route path="/profile-edit" element={
          <ProtectedRoute>
            <UserProfileEdit />
          </ProtectedRoute>
        } />
        <Route path="/password-edit" element={
          <ProtectedRoute>
            <UserPasswordEdit />
          </ProtectedRoute>
        } />
      </Route>
      <Route path="/account-delete" element={
        <ProtectedRoute>
          <AccountDeleteForm />
        </ProtectedRoute>
      } />
    </Routes>
  );
};

export default AppRoutes;
