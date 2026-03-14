import { useState } from 'react';
import { createTask } from '../api';

function TaskForm({ onTaskCreated }) {
  const [formData, setFormData] = useState({
    title: "",
    description: "",
    priority: "medium",
    category: "other",
    duration_value: 30,
    duration_unit: "minutes",
    start_date: "",
    end_date: "",
    estimated_duration: 30,
    deadline: "",
  });
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);

  const handleSubmit = async (e) => {
    e.preventDefault();

    if (!formData.title.trim()) {
      setError("Title is required");
      return;
    }

    if (formData.duration_value < 1) {
      setError("Duration must be at least 1");
      return;
    }

    if (
      formData.start_date &&
      formData.end_date &&
      formData.end_date < formData.start_date
    ) {
      setError("End date cannot be earlier than start date");
      return;
    }

    let estimatedDurationMinutes = formData.duration_value;

    if (formData.duration_unit === "hours") {
      estimatedDurationMinutes = formData.duration_value * 60;
    } else if (formData.duration_unit === "seconds") {
      estimatedDurationMinutes = Math.ceil(formData.duration_value / 60);
    }

    const payload = {
      ...formData,
      estimated_duration: estimatedDurationMinutes,
      deadline: formData.end_date || "",
    };

    setLoading(true);
    setError(null);

    try {
      const response = await createTask(payload);
      if (onTaskCreated) {
        onTaskCreated(response.data);
      }

      setFormData({
        title: "",
        description: "",
        priority: "medium",
        category: "other",
        duration_value: 30,
        duration_unit: "minutes",
        start_date: "",
        end_date: "",
        estimated_duration: 30,
        deadline: "",
      });
    } catch (err) {
      setError("Failed to create task");
      console.error("Error:", err);
    } finally {
      setLoading(false);
    }
  };

  const handleChange = (e) => {
    const { name, value } = e.target;
    setFormData((prev) => ({
      ...prev,
      [name]:
        name === "estimated_duration" || name === "duration_value"
          ? parseInt(value) || 0
          : value,
    }));
  };

  return (
    <form onSubmit={handleSubmit} style={{ marginBottom: "2rem" }}>
      <h2>Create New Task</h2>
      {error && (
        <div style={{ color: "#f44336", marginBottom: "1rem" }}>{error}</div>
      )}

      <div style={{ display: "flex", flexDirection: "column", gap: "1rem" }}>
        <input
          type="text"
          name="title"
          value={formData.title}
          onChange={handleChange}
          placeholder="Task title *"
          required
          style={{
            padding: "0.75rem",
            fontSize: "1rem",
            border: "2px solid #ddd",
            borderRadius: "8px",
          }}
        />

        <textarea
          name="description"
          value={formData.description}
          onChange={handleChange}
          placeholder="Task description (optional)"
          style={{
            padding: "0.75rem",
            fontSize: "1rem",
            border: "2px solid #ddd",
            borderRadius: "8px",
            minHeight: "80px",
            resize: "vertical",
          }}
        />
        <p style={{ margin: "0", color: "#666", fontSize: "0.9rem" }}>
          You can enter duration in seconds, minutes, or hours, and optionally
          choose a start and finish date.
        </p>

        <div
          style={{
            display: "grid",
            gridTemplateColumns: "repeat(auto-fit, minmax(200px, 1fr))",
            gap: "1rem",
          }}
        >
          <div>
            <label
              style={{
                display: "block",
                marginBottom: "0.5rem",
                fontWeight: "bold",
              }}
            >
              Priority
            </label>
            <select
              name="priority"
              value={formData.priority}
              onChange={handleChange}
              style={{
                width: "100%",
                padding: "0.75rem",
                fontSize: "1rem",
                border: "2px solid #ddd",
                borderRadius: "8px",
              }}
            >
              <option value="low">Low</option>
              <option value="medium">Medium</option>
              <option value="high">High</option>
            </select>
          </div>

          <div>
            <label
              style={{
                display: "block",
                marginBottom: "0.5rem",
                fontWeight: "bold",
              }}
            >
              Category
            </label>
            <select
              name="category"
              value={formData.category}
              onChange={handleChange}
              style={{
                width: "100%",
                padding: "0.75rem",
                fontSize: "1rem",
                border: "2px solid #ddd",
                borderRadius: "8px",
              }}
            >
              <option value="work">Work</option>
              <option value="personal">Personal</option>
              <option value="health">Health</option>
              <option value="other">Other</option>
            </select>
          </div>

          <div>
            <label
              style={{
                display: "block",
                marginBottom: "0.5rem",
                fontWeight: "bold",
              }}
            >
              Duration
            </label>
            <input
              type="number"
              name="duration_value"
              value={formData.duration_value}
              onChange={handleChange}
              min="1"
              style={{
                width: "100%",
                padding: "0.75rem",
                fontSize: "1rem",
                border: "2px solid #ddd",
                borderRadius: "8px",
              }}
            />
          </div>

          <div>
            <label
              style={{
                display: "block",
                marginBottom: "0.5rem",
                fontWeight: "bold",
              }}
            >
              Duration Unit
            </label>
            <select
              name="duration_unit"
              value={formData.duration_unit}
              onChange={handleChange}
              style={{
                width: "100%",
                padding: "0.75rem",
                fontSize: "1rem",
                border: "2px solid #ddd",
                borderRadius: "8px",
              }}
            >
              <option value="seconds">Seconds</option>
              <option value="minutes">Minutes</option>
              <option value="hours">Hours</option>
            </select>
          </div>

          <div>
            <label
              style={{
                display: "block",
                marginBottom: "0.5rem",
                fontWeight: "bold",
              }}
            >
              Start Date (optional)
            </label>
            <input
              type="date"
              name="start_date"
              value={formData.start_date}
              onChange={handleChange}
              style={{
                width: "100%",
                padding: "0.75rem",
                fontSize: "1rem",
                border: "2px solid #ddd",
                borderRadius: "8px",
              }}
            />
          </div>

          <div>
            <label
              style={{
                display: "block",
                marginBottom: "0.5rem",
                fontWeight: "bold",
              }}
            >
              Finish Date (optional)
            </label>
            <input
              type="date"
              name="end_date"
              value={formData.end_date}
              onChange={handleChange}
              style={{
                width: "100%",
                padding: "0.75rem",
                fontSize: "1rem",
                border: "2px solid #ddd",
                borderRadius: "8px",
              }}
            />
          </div>
        </div>

        <button
          type="submit"
          disabled={loading}
          style={{
            padding: "0.75rem 2rem",
            fontSize: "1rem",
            backgroundColor: "#007bff",
            color: "white",
            border: "none",
            borderRadius: "8px",
            cursor: loading ? "not-allowed" : "pointer",
            opacity: loading ? 0.6 : 1,
          }}
        >
          {loading ? "Creating..." : "Create Task"}
        </button>
      </div>
    </form>
  );
}

export default TaskForm;


