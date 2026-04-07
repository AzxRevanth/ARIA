import { useState, useEffect, useRef } from 'react';
import { getBriefing, sendMessage } from '../services/api';
import '../styles/VoiceInterface.css';

export default function VoiceInterface({ sessionId, userEmail, onSignOut }) {
  const [isOn, setIsOn] = useState(false);
  const [isListening, setIsListening] = useState(false);
  const [isSpeaking, setIsSpeaking] = useState(false);
  const [transcript, setTranscript] = useState('');
  const [messages, setMessages] = useState([]);
  const [showChat, setShowChat] = useState(false);
  const [loading, setLoading] = useState(false);

  const recognitionRef = useRef(null);
  const synthRef = useRef(window.speechSynthesis);

  // Initialize Speech Recognition
  useEffect(() => {
    if ('webkitSpeechRecognition' in window || 'SpeechRecognition' in window) {
      const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
      recognitionRef.current = new SpeechRecognition();
      recognitionRef.current.continuous = false;
      recognitionRef.current.interimResults = false;
      recognitionRef.current.lang = 'en-US';

      recognitionRef.current.onresult = (event) => {
        const text = event.results[0][0].transcript;
        setTranscript(text);
        handleVoiceInput(text);
      };

      recognitionRef.current.onend = () => {
        setIsListening(false);
      };

      recognitionRef.current.onerror = (event) => {
        console.error('Speech recognition error:', event.error);
        setIsListening(false);
      };
    }
  }, []);

  const speak = (text) => {
    return new Promise((resolve) => {
      const utterance = new SpeechSynthesisUtterance(text);
      utterance.rate = 1.0;
      utterance.pitch = 1.0;
      utterance.volume = 1.0;
      
      utterance.onstart = () => setIsSpeaking(true);
      utterance.onend = () => {
        setIsSpeaking(false);
        resolve();
      };
      
      synthRef.current.speak(utterance);
    });
  };

  const handleToggle = async () => {
    if (!isOn) {
      // Turn on - Morning briefing
      setIsOn(true);
      setLoading(true);
      try {
        const response = await getBriefing(sessionId, 'morning');
        setMessages([{ role: 'assistant', content: response.briefing }]);
        await speak(response.briefing);
      } catch (error) {
        console.error('Error getting morning briefing:', error);
        alert('Failed to get morning briefing');
      } finally {
        setLoading(false);
      }
    } else {
      // Turn off - Evening briefing
      setLoading(true);
      try {
        const response = await getBriefing(sessionId, 'evening');
        setMessages(prev => [...prev, { role: 'assistant', content: response.briefing }]);
        await speak(response.briefing);
      } catch (error) {
        console.error('Error getting evening briefing:', error);
        alert('Failed to get evening briefing');
      } finally {
        setLoading(false);
        setIsOn(false);
      }
    }
  };

  const startListening = () => {
    if (recognitionRef.current && !isListening && !isSpeaking) {
      setIsListening(true);
      recognitionRef.current.start();
    }
  };

  const stopListening = () => {
    if (recognitionRef.current && isListening) {
      recognitionRef.current.stop();
    }
  };

  const handleVoiceInput = async (text) => {
    setMessages(prev => [...prev, { role: 'user', content: text }]);
    setLoading(true);

    try {
      const response = await sendMessage(sessionId, text);
      setMessages(prev => [...prev, { role: 'assistant', content: response.response }]);
      await speak(response.response);
    } catch (error) {
      console.error('Error sending message:', error);
      const errorMsg = 'Sorry, I encountered an error. Please try again.';
      setMessages(prev => [...prev, { role: 'assistant', content: errorMsg }]);
      await speak(errorMsg);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div className="voice-interface">
      <header className="header">
        <h1>Cleo</h1>
        <div className="user-info">
          <span>{userEmail}</span>
          <button onClick={onSignOut} className="signout-btn">Sign Out</button>
        </div>
      </header>

      <div className="main-content">
        <div className="status-indicator">
          <div className={`status-dot ${isOn ? 'on' : 'off'}`}></div>
          <span>{isOn ? 'Active' : 'Inactive'}</span>
        </div>

        <div className="toggle-container">
          <button
            onClick={handleToggle}
            className={`toggle-btn ${isOn ? 'on' : 'off'}`}
            disabled={loading}
          >
            {loading ? 'Loading...' : isOn ? 'End Day' : 'Start Day'}
          </button>
        </div>

        {isOn && (
          <div className="voice-controls">
            <button
              onMouseDown={startListening}
              onMouseUp={stopListening}
              onTouchStart={startListening}
              onTouchEnd={stopListening}
              className={`talk-btn ${isListening ? 'listening' : ''} ${isSpeaking ? 'speaking' : ''}`}
              disabled={loading || isSpeaking}
            >
              <div className="mic-icon">
                {isListening ? '🎤' : isSpeaking ? '🔊' : '🎙️'}
              </div>
              <span>
                {isListening ? 'Listening...' : isSpeaking ? 'Speaking...' : 'Hold to Talk'}
              </span>
            </button>

            {transcript && (
              <div className="transcript">
                <p>You said: "{transcript}"</p>
              </div>
            )}
          </div>
        )}

        {isOn && (
          <button
            onClick={() => setShowChat(!showChat)}
            className="toggle-chat-btn"
          >
            {showChat ? 'Hide' : 'Show'} Chat History
          </button>
        )}

        {showChat && (
          <div className="chat-history">
            {messages.map((msg, idx) => (
              <div key={idx} className={`message ${msg.role}`}>
                <strong>{msg.role === 'user' ? 'You' : 'Cleo'}:</strong>
                <p>{msg.content}</p>
              </div>
            ))}
          </div>
        )}
      </div>
    </div>
  );
}
