import { useState } from 'react';
import '../styles/Onboarding.css';

export default function Onboarding({ onComplete }) {
  const [formData, setFormData] = useState({
    name: '',
    workplace: '',
    role: '',
    work_hours: '',
    expectations: '',
  });

  const handleChange = (e) => {
    setFormData({
      ...formData,
      [e.target.name]: e.target.value,
    });
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    onComplete(formData);
  };

  return (
    <div className="onboarding-container">
      <div className="onboarding-card">
        <h2>Welcome to Cleo!</h2>
        <p>Let's get to know you better</p>
        
        <form onSubmit={handleSubmit}>
          <div className="form-group">
            <label>What is your name?</label>
            <input
              type="text"
              name="name"
              value={formData.name}
              onChange={handleChange}
              placeholder="John Doe"
              required
            />
          </div>

          <div className="form-group">
            <label>Where do you work?</label>
            <input
              type="text"
              name="workplace"
              value={formData.workplace}
              onChange={handleChange}
              placeholder="Acme Corp"
              required
            />
          </div>

          <div className="form-group">
            <label>What is your role?</label>
            <input
              type="text"
              name="role"
              value={formData.role}
              onChange={handleChange}
              placeholder="Software Engineer"
              required
            />
          </div>

          <div className="form-group">
            <label>Your work hours?</label>
            <input
              type="text"
              name="work_hours"
              value={formData.work_hours}
              onChange={handleChange}
              placeholder="9 AM - 5 PM"
              required
            />
          </div>

          <div className="form-group">
            <label>What do you expect from Aria?</label>
            <textarea
              name="expectations"
              value={formData.expectations}
              onChange={handleChange}
              placeholder="Help me manage my calendar, emails, and tasks efficiently..."
              rows="4"
              required
            />
          </div>

          <button type="submit" className="submit-btn">
            Get Started
          </button>
        </form>
      </div>
    </div>
  );
}
