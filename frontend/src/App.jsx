import { useState, useEffect } from 'react';
import { signOut, onAuthStateChanged } from 'firebase/auth';
import { auth } from './services/firebase';
import { createSession, completeOnboarding } from './services/api';
import Login from './components/Login';
import Onboarding from './components/Onboarding';
import VoiceInterface from './components/VoiceInterface';
import './styles/App.css';

export default function App() {
  const [user, setUser] = useState(null);
  const [sessionId, setSessionId] = useState(null);
  const [needsOnboarding, setNeedsOnboarding] = useState(false);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    const unsubscribe = onAuthStateChanged(auth, async (currentUser) => {
      if (currentUser) {
        setUser(currentUser);
        await initializeSession(currentUser);
      } else {
        setUser(null);
        setSessionId(null);
        setNeedsOnboarding(false);
      }
      setLoading(false);
    });

    return () => unsubscribe();
  }, []);

  const initializeSession = async (user) => {
    try {
      const idToken = await user.getIdToken();
      const response = await createSession(idToken);
      setSessionId(response.session_id);
      setNeedsOnboarding(response.needs_onboarding);
    } catch (error) {
      console.error('Session creation error:', error);
      alert('Failed to create session. Please try again.');
    }
  };

  const handleLogin = async (idToken) => {
    try {
      const response = await createSession(idToken);
      setSessionId(response.session_id);
      setNeedsOnboarding(response.needs_onboarding);
    } catch (error) {
      console.error('Login error:', error);
      alert('Failed to login. Please try again.');
    }
  };

  const handleOnboardingComplete = async (data) => {
    try {
      await completeOnboarding(sessionId, data);
      setNeedsOnboarding(false);
    } catch (error) {
      console.error('Onboarding error:', error);
      alert('Failed to complete onboarding. Please try again.');
    }
  };

  const handleSignOut = async () => {
    try {
      await signOut(auth);
      setUser(null);
      setSessionId(null);
      setNeedsOnboarding(false);
    } catch (error) {
      console.error('Sign out error:', error);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading...</p>
      </div>
    );
  }

  if (!user) {
    return <Login onLogin={handleLogin} />;
  }

  if (needsOnboarding) {
    return <Onboarding onComplete={handleOnboardingComplete} />;
  }

  return (
    <VoiceInterface
      sessionId={sessionId}
      userEmail={user.email}
      onSignOut={handleSignOut}
    />
  );
}
