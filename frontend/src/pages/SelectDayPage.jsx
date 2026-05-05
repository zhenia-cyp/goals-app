import { useState, useContext, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import { AuthContext } from "../context/AuthContext";
import "react-datepicker/dist/react-datepicker.css";
import '../styles/pages/_selectdaypage.scss';
import DatePicker from "react-datepicker";

const SelectDayPage = () => {
  const { token } = useContext(AuthContext);
  const [selectedDate, setSelectedDate] = useState(null);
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
          if (data && data.day) {
            const savedDate = new Date(data.day);
            setSelectedDate(savedDate);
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

  const handleContinue = async () => {
    if (!selectedDate) return;

    try {
      const response = await fetch(`${baseUrl}/users/collect/day/`, {
        method: "POST",
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          day: selectedDate.toISOString().split('T')[0], // YYYY-MM-DD
        }),
      });

      if (response.ok) {
        setTimeout(() => {
          navigate('/select/days');
        }, 1000);
      } else {
        console.error("Failed to save the date.");
      }
    } catch (error) {
      console.error("Error while saving the date:", error);
    }
  };

  return (
    <div className="select-day-page">
      <div className="form-box">
        <DatePicker
          selected={selectedDate}
          onChange={(date) => setSelectedDate(date)}
          dateFormat="yyyy-MM-dd"
          placeholderText="select a date"
          minDate={new Date()}
          className="datepicker-input"
        />
        <button
          onClick={handleContinue}
          disabled={!selectedDate}
          className="next-button"
        >
          next
        </button>
      </div>
    </div>
  );
};

export default SelectDayPage;
