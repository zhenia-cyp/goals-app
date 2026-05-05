import { useState, useEffect, useContext } from "react";
import { useNavigate } from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import "../styles/pages/_wekdayselectorpage.scss";


const WeekdaySelectorPage = () => {
  const { token } = useContext(AuthContext);
  const [selectedDays, setSelectedDays] = useState([]);
  const navigate = useNavigate();
  const baseUrl = "http://0.0.0.0:8000";
  const [savedSchedule, setSavedSchedule] = useState({});


  const daysOfWeek = [
    "Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"
  ];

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
          console.log('WeekdaySelectorPage:',data)

          if (data && data.days) {
            setSelectedDays(data.days);
          }
          if (data && data.schedule) {
                setSavedSchedule(data.schedule);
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
  }, [token]);

  const toggleDay = (day) => {
    setSelectedDays((prevSelected) =>
      prevSelected.includes(day)
        ? prevSelected.filter((d) => d !== day)
        : [...prevSelected, day]
    );
  };

  const handleContinue = async () => {
    if (selectedDays.length === 0) return;

    try {
      const response = await fetch(`${baseUrl}/users/collect/week/days/`, {
        method: "POST",
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          days: selectedDays,
        }),
      });

      if (response.ok) {
        setTimeout(() => {
          navigate('/schedule/days');
        }, 1000);
      } else {
        console.error("Failed to save selected days");
      }
    } catch (error) {
      console.error("Error while saving days:", error);
    }
  };

  return (
  <div className="select-days-page">
    <div className="form-box">
      <h2>Select days of the week</h2>
      <div className="checkbox-group">
        {daysOfWeek.map((day) => (
          <label key={day} className="checkbox-label">
            <input
              type="checkbox"
              value={day}
              checked={selectedDays.includes(day)}
              onChange={() => toggleDay(day)}
            />
            {day}

          </label>
        ))}
      </div>
      <button
        onClick={handleContinue}
        disabled={selectedDays.length === 0}
        className="next-button"
      >
        next
      </button>
    </div>
  </div>
);

};

export default WeekdaySelectorPage;