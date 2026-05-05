import React, { useState, useEffect, useContext, useRef } from 'react';
import { AuthContext } from '../context/AuthContext';
import '../styles/pages/_goalpage.scss';
import {Link, useNavigate} from "react-router-dom";

const CreateGoalPage = () => {
  const { token } = useContext(AuthContext);
  const baseUrl = "http://0.0.0.0:8000";
  const calledRef = useRef(false);
  const [goals, setGoals] = useState([]);
  const [stepStatuses, setStepStatuses] = useState({});
  const [stepSchedules, setStepSchedules] = useState({});
  const [loading, setLoading] = useState(true);
  const [message, setMessage] = useState('');
  const [exportLoading, setExportLoading] = useState(false);
  const [calendarStatuses, setCalendarStatuses] = useState(false);
  const [selectedSteps, setSelectedSteps] = useState({});
  const [exportAllLoading, setExportAllLoading] = useState({});
  const [exportSelectedLoading, setExportSelectedLoading] = useState({});
  const [deletedSteps, setDeletedSteps] = useState({});
  const navigate = useNavigate();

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
        console.log("Fetched saved data:", data);
        return data;
      } else {
        console.error("Failed to fetch saved data");
        return {};
      }
    } catch (error) {
      console.error("Error fetching saved data:", error);
      return {};
    }
  };

  const createGoal = async (calendarData) => {
    const calendarDataPlusTimezone= {
      ...calendarData,
      timezone: Intl.DateTimeFormat().resolvedOptions().timeZone

    };
    try {
      const response = await fetch(`${baseUrl}/goals/create/`, {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify(calendarDataPlusTimezone),
      });

      if (response.ok) {
        const steps = await response.json();
        console.log("Goal created with steps:", steps);
        await fetchGoals();
      } else {
        const err = await response.json();
        setMessage(err.detail || "❌ Failed to create goal");
      }
    } catch (error) {
      console.error("Error creating goal:", error);
      setMessage("Error creating goal");
    } finally {
      setLoading(false);
    }
  };

  const fetchGoals = async () => {
    try {
      const response = await fetch(`${baseUrl}/goals/all/`, {
        method: 'GET',
        headers: {
          Authorization: `Bearer ${token}`,
        },
      });

      if (response.ok) {
        const data = await response.json();
        setGoals(data);

        const newStepStatuses = {};
        const newStepSchedules = {};

        data.forEach(goal => {
          goal.steps.forEach(step => {
            newStepStatuses[step.id] = step.status;
            newStepSchedules[step.id] = {
              date: step.start_date ? new Date(step.start_date) : null,
              time: step.start_time
                ? new Date(`1970-01-01T${step.start_time.length === 5 ? step.start_time + ':00' : step.start_time}`)
                : null,
              daysPerWeek: step.days_per_week || ''
            };
          });
        });

        setStepStatuses(newStepStatuses);
        setStepSchedules(newStepSchedules);
      } else {
        const errorData = await response.json();
        setMessage(errorData.detail || 'Failed to fetch goals');
      }
    } catch (error) {
      setMessage('Error fetching goals');
    }
  };

  const toggleStepSelection = (goalId, stepId) => {
  setSelectedSteps(prev => {
    const current = prev[goalId] || [];
    const updated = current.includes(stepId)
      ? current.filter(id => id !== stepId)
      : [...current, stepId];
    return { ...prev, [goalId]: updated };
  });
};

  const handleStatusChange = async (stepId, newStatus) => {
    try {
      const response = await fetch(`${baseUrl}/steps/${stepId}/status/`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({ status: newStatus }),
      });

      if (response.ok) {
        setStepStatuses(prev => ({ ...prev, [stepId]: newStatus }));
      } else {
        const errorData = await response.json();
        setMessage(errorData.detail || 'Failed to update step status.');
      }
    } catch (error) {
      setMessage('Error updating status');
    }
  };

  const handleStepScheduleChange = (stepId, field, value) => {
    setStepSchedules((prev) => ({
      ...prev,
      [stepId]: {
        ...prev[stepId],
        [field]: value,
      },
    }));
  };

  const handleSaveStepToCalendar = async (stepId) => {
    const schedule = stepSchedules[stepId];
    if (!schedule?.date || !schedule?.time || !schedule?.daysPerWeek) {
      setMessage("❌ Please select date, time and number of days per week");
      return;
    }

    const now = new Date();
    const selectedDate = new Date(
      schedule.date.getFullYear(),
      schedule.date.getMonth(),
      schedule.date.getDate(),
      schedule.time.getHours(),
      schedule.time.getMinutes()
    );

    if (selectedDate <= now) {
      setMessage("❌ Date and time cannot be in the past");
      return;
    }

    try {
      const response = await fetch(`${baseUrl}/steps/save/schedule/`, {
        method: 'PATCH',
        headers: {
          'Content-Type': 'application/json',
          Authorization: `Bearer ${token}`,
        },
        body: JSON.stringify({
          step_id: stepId,
          date: schedule.date.toISOString().split('T')[0],
          time: schedule.time.toTimeString().split(' ')[0],
          days_per_week: schedule.daysPerWeek,
        }),
      });

      if (!response.ok) {
        const errorData = await response.json();
        setMessage(errorData.detail || "❌ Failed to save.");
      }
    } catch (error) {
      setMessage("Error while saving step schedule.");
    }
  };

  const exportSelectedStepsToCalendar = async (goalId) => {
  const steps = selectedSteps[goalId];
  if (!steps || steps.length === 0) return;

  setExportSelectedLoading(prev => ({ ...prev, [goalId]: true }));
  try {
    const response = await fetch(`${baseUrl}/goals/${goalId}/export/selected/`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
        Authorization: `Bearer ${token}`,
      },
      body: JSON.stringify({ step_ids: steps }),
    });

    if (response.ok) {
      setSelectedSteps(prev => ({ ...prev, [goalId]: [] }));
      await fetchGoals();
      await checkCalendar();
    } else {
      const error = await response.json();
      setMessage(error.detail || "Failed to export selected steps");
    }
  } catch {
    setMessage("Error exporting selected steps");
  } finally {
    setExportSelectedLoading(prev => ({ ...prev, [goalId]: false }));
  }
};

  const checkCalendar = async () => {
  try {
    const response = await fetch(`${baseUrl}/goals/calendar/steps/exists/`, {
      method: 'GET',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (response.ok) {
      const data = await response.json();
      const updated = {};
      data.forEach(({ step_id, exists }) => {
        updated[step_id] = !exists;
      });
      setDeletedSteps(updated);
    }
  } catch (error) {
    console.error("Calendar check error:", error);
  }
};
  const handleDeleteGoal = async (goalId) => {
  try {
    const response = await fetch(`${baseUrl}/goals/delete/${goalId}/`, {
      method: 'DELETE',
      headers: {
        Authorization: `Bearer ${token}`,
      },
    });

    if (response.ok) {
      setGoals(prevGoals => prevGoals.filter(goal => goal.id !== goalId));

    } else {
      const error = await response.json();
      setMessage(error.detail || "❌ Failed to delete goal");
    }
  } catch (error) {
    setMessage("❌ Error deleting goal");
  }
  };

  const toggleDeleteStep = async (goalId, stepId) => {
  const isDeleted = deletedSteps[stepId];

  setDeletedSteps((prev) => ({
    ...prev,
    [stepId]: !isDeleted,
  }));

  try {
    const endpoint = isDeleted
      ? `${baseUrl}/goals/calendar/step/restore/${stepId}/`
      : `${baseUrl}/goals/calendar/step/delete/${stepId}/`;

    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {
        Authorization: `Bearer ${token}`,
      },

    });
    console.log('response', response);
    if (!response.ok) {
      const error = await response.json();
      setMessage(error.detail || "❌ Calendar update failed");
    }
  } catch (error) {
    setMessage("❌ Error updating calendar");
  }
};

   useEffect(() => {

    const init = async () => {
      if (calledRef.current) return;
      calledRef.current = true;
      const data = await fetchSavedData();
      const hasData = data && Object.keys(data).length > 0;
      if (hasData) {
        await createGoal(data);
      }
      await fetchGoals();
      await checkCalendar()
      setLoading(false);
    };

    init();
  }, [fetchGoals, navigate]);

  return (
  <div className="flex flex-col items-center justify-center min-h-screen bg-gray-100 goal">
    <div className="bg-white p-6 rounded-lg shadow-md w-full max-w-md">
      {loading ? (
        <p className="text-center text-blue-500 animate-pulse">
          ⏳ Creating your goal...
        </p>
      ) : (
        <>
          {message && (
            <p className="mt-4 text-center text-sm text-gray-700">
              {message}
            </p>
          )}

          {goals.length > 0 ? ( // ✅ умовний рендер
            <>
              <p className="text-lg font-bold mb-4">My goals:</p>
              {goals.map((goal, index) => (
                <div key={goal.id} className="mb-4">
                  <div className="goal-title-delete">
                    <p className="goal-title">
                      {index + 1}. {goal.text}
                    </p>
                    <button
                      className="delete-goal-button"
                      onClick={() => handleDeleteGoal(goal.id)}
                      title="delete goal"
                    >
                      X
                    </button>
                  </div>

                  <ul className="list-disc pl-4 mt-2">
                    {goal.steps.map((step) => (
                      <li
                        key={step.id}
                        className={`text-sm text-gray-700 mb-2 ${
                          deletedSteps[step.id]
                            ? "line-through opacity-60"
                            : ""
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <div className="step-line">
                            <input
                              type="checkbox"
                              checked={
                                selectedSteps[goal.id]?.includes(step.id) ||
                                false
                              }
                              onChange={() =>
                                toggleStepSelection(goal.id, step.id)
                              }
                            />
                            <span className="step-text">{step.text}</span>
                          </div>
                          <button
                            onClick={() =>
                              toggleDeleteStep(goal.id, step.id)
                            }
                            className="delete-btn"
                            title={
                              deletedSteps[step.id]
                                ? "restore step"
                                : "remove from calendar"
                            }
                          >
                            {deletedSteps[step.id] ? "back" : "delete"}
                          </button>
                        </div>

                        <div className="radio-buttons mt-1 ml-6">
                          {["todo", "in progress", "done"].map((status) => (
                            <label key={status} className="radio-name">
                              <input
                                type="radio"
                                name={`status-${step.id}`}
                                value={status}
                                checked={stepStatuses[step.id] === status}
                                onChange={() =>
                                  handleStatusChange(step.id, status)
                                }
                                disabled={deletedSteps[step.id]}
                              />
                              {status}
                            </label>
                          ))}
                        </div>
                      </li>
                    ))}

                    <li className="text-sm text-gray-700 mb-2 font-semibold flex items-center gap-2">
                      <input
                        type="checkbox"
                        checked={
                          goal.steps.length > 0 &&
                          goal.steps.every((step) =>
                            selectedSteps[goal.id]?.includes(step.id)
                          )
                        }
                        onChange={(e) => {
                          const checked = e.target.checked;
                          setSelectedSteps((prev) => ({
                            ...prev,
                            [goal.id]: checked
                              ? goal.steps.map((step) => step.id)
                              : [],
                          }));
                        }}
                      />
                      select all steps
                    </li>
                  </ul>

                  <div className="goal-button-group">
                    <button
                      onClick={() =>
                        exportSelectedStepsToCalendar(goal.id)
                      }
                      className="selected-export-button"
                    >
                      {exportSelectedLoading[goal.id]
                        ? "Exporting..."
                        : "send steps to google calendar"}
                    </button>
                  </div>

                  <hr className="my-6 border-t border-dashed border-gray-300" />
                </div>
              ))}
            </>
          ) : (
            // ✅ Показуємо, якщо goals.length === 0
            <div className="text-center mt-8">
              <p className="text-gray-600 text-base mb-4">
                You don’t have any goals yet.
              </p>
               <Link
                  to="/"
                  className="text-blue-600 underline hover:text-blue-800 transition"
                >
                  Create a goal
                </Link>
            </div>
          )}
        </>
      )}
    </div>
  </div>
);

};

export default CreateGoalPage;
