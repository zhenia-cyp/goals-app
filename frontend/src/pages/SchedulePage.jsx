import { useState, useEffect, useContext } from "react";
import { useNavigate } from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import "../styles/pages/_schedulepage.scss";

const SchedulePage = () => {
  const { token } = useContext(AuthContext);
  const [schedule, setSchedule] = useState({});
  const [selectedDays, setSelectedDays] = useState([]);
  const [errors, setErrors] = useState({});
  const navigate = useNavigate();
  const baseUrl = "http://0.0.0.0:8000";


  useEffect(() => {
  const fetchSavedData = async () => {
    try {
      const response = await fetch(`${baseUrl}/users/saved/data/`, {
        method: "GET",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();

        const scheduleFromDB = data.schedule || {};
        const daysFromDB = data.days || [];

        const allDaysSet = new Set([...Object.keys(scheduleFromDB), ...daysFromDB]);
        const mergedSchedule = {};

        allDaysSet.forEach((day) => {
          mergedSchedule[day] = {
            from_time: scheduleFromDB[day]?.from_time || "",
            to_time: scheduleFromDB[day]?.to_time || "",
          };
        });

        setSelectedDays([...allDaysSet]);
        setSchedule(mergedSchedule);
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

  const handleTimeChange = (day, field, value) => {
    setSchedule((prev) => ({
      ...prev,
      [day]: {
        ...prev[day],
        [field]: value,
      },
    }));
  };

  const validateSchedule = () => {
    const newErrors = {};
    for (const day of selectedDays) {
      const { from_time, to_time } = schedule[day] || {};
      if (!from_time || !to_time) {
        newErrors[day] = "Both time fields are required.";
      } else if (from_time >= to_time) {
        newErrors[day] = "'From' time must be earlier than 'To' time.";
      }
    }
    setErrors(newErrors);
    return Object.keys(newErrors).length === 0;
  };

  const handleContinue = async () => {
    if (!validateSchedule()) return;

    try {
      const response = await fetch(`${baseUrl}/users/collect/schedule/`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ schedule }),
      });

      if (response.ok) {

        navigate("/goals");
      } else {
        console.error("Failed to save schedule");
      }
    } catch (error) {
      console.error("Error saving schedule:", error);
    }
  };

  return (
    <div className="schedule-page">
      <div className="form-box">
        <h2>Select your time ranges</h2>
        {selectedDays.map((day) => (
          <div key={day} className="day-schedule">
            <label className="day-label">{day}</label>
            <div className="time-inputs">
              <input
                type="time"
                step="60"
                value={schedule[day]?.from_time || ""}
                onChange={(e) => handleTimeChange(day, "from_time", e.target.value)}
              />
              <span>to</span>
              <input
                type="time"
                step="60"
                value={schedule[day]?.to_time || ""}
                onChange={(e) => handleTimeChange(day, "to_time", e.target.value)}
              />
            </div>
            {errors[day] && <div className="error">{errors[day]}</div>}
          </div>
        ))}
        <button className="next-button" onClick={handleContinue}>
          next
        </button>
      </div>
    </div>
  );
};

export default SchedulePage;