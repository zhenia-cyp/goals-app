import React, { useState, useContext, useEffect } from "react";
import {Link, useNavigate} from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import '../styles/pages/_creategoalpage.scss';

const CreateGoalPage = () => {
  const { token } = useContext(AuthContext);
  const [goal, setGoal] = useState("");
  const navigate = useNavigate();
  const baseUrl = "http://0.0.0.0:8000";



  useEffect(() => {
    const fetchSavedData = async () => {
      try {
        const response = await fetch(`${baseUrl}/users/saved/data/`, {
          method: "GET",
          headers: {
            'Content-Type': 'application/json',
            Authorization: `Bearer ${token}`,
          }
        });

        if (response.ok) {
          const data = await response.json();

          if (data && data.goal) {
            setGoal(data.goal);
          }
        } else {
          console.error("Failed to fetch saved data");
        }
      } catch (error) {
        console.error("Error fetching saved data:", error);
      }
    };

    if (token) {
      fetchSavedData();
    }
  }, [token, baseUrl]);

  const handleContinue = async () => {
    if (!goal) return;
    try {
      const response = await fetch(`${baseUrl}/users/collect/goal/`, {
        method: "POST",
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          goal: goal,
        }),
      });
      if (!response.ok) {
        console.error("Failed to save the goal.");
      }
      setTimeout(() => {
        navigate('/select/day');
      }, 1000);
    } catch (error) {
      console.error("Error while saving the goal:", error);
    }
  };

  return (
    <div className='goal'>
      <div className="navbar__logo">
            <Link to="/goals" className="navbar__logo-link">-- My goals --</Link>
        </div>
      <div className='goal-container'>

        <input className='goal-input'
          type="text"
          value={goal}
          onChange={(e) => setGoal(e.target.value)}
          placeholder="Enter your goal"
          required
        />
        <button className='goal-btn' onClick={handleContinue} >
          next
        </button>
      </div>
    </div>
  );
};

export default CreateGoalPage;