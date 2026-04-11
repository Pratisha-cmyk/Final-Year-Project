import { useState } from "react";
import { extractTasks, decideTasks, createTasksBatch } from "../api";

function TaskExtractor({ onTasksCreated }) {
  const [text, setText] = useState("");
  const [answers, setAnswers] = useState("");
  const [loading, setLoading] = useState(false);
  const [tasks, setTasks] = useState([]);
  const [message, setMessage] = useState("");
  const [followupQuestions, setFollowupQuestions] = useState([]);
  const [firstTask, setFirstTask] = useState("");
  const [plan, setPlan] = useState([]);
  const [reason, setReason] = useState("");
  const [afterTask, setAfterTask] = useState("");
  const [needsFollowup, setNeedsFollowup] = useState(false);
  const [error, setError] = useState(null);
  const [success, setSuccess] = useState(false);

  const handleExtract = async (e) => {
    e.preventDefault();

    if (!text.trim()) return;

    setLoading(true);
    setError(null);
    setSuccess(false);
    setTasks([]);
    setMessage("");
    setFollowupQuestions([]);
    setFirstTask("");
    setPlan([]);
    setReason("");
    setAfterTask("");
    setNeedsFollowup(false);
    setAnswers("");

    try {
      const response = await extractTasks(text);

      setMessage(response.data.message || "");
      setNeedsFollowup(response.data.needs_followup || false);
      setFollowupQuestions(response.data.followup_questions || []);

      const returnedTasks = response.data.tasks || [];
      const formattedTasks = returnedTasks.map((taskText) => ({
        title: taskText,
        priority: "medium",
        category: "work",
      }));

      setTasks(formattedTasks);
    } catch (err) {
      setError("Failed to analyze your text. Please try again.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleDecide = async () => {
    if (!text.trim()) return;

    setLoading(true);
    setError(null);

    try {
      const response = await decideTasks(text, answers);

      setMessage(response.data.message || "");
      setFirstTask(response.data.first_task || "");
      setReason(response.data.reason || "");
      setAfterTask(response.data.after_task || "");
      setPlan(response.data.plan || []);
      setNeedsFollowup(false);

      const returnedTasks = response.data.tasks || [];
      const formattedTasks = returnedTasks.map((taskText) => ({
        title: taskText,
        priority: taskText === response.data.first_task ? "high" : "medium",
        category: "work",
      }));

      setTasks(formattedTasks);
    } catch (err) {
      setError("Failed to decide the best task. Please try again.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  const handleCreateTasks = async () => {
    if (tasks.length === 0) return;

    setLoading(true);
    setError(null);

    try {
      await createTasksBatch(tasks);
      setSuccess(true);
      setText("");
      setAnswers("");
      setTasks([]);
      setMessage("");
      setFollowupQuestions([]);
      setFirstTask("");
      setPlan([]);
      setReason("");
      setAfterTask("");
      setNeedsFollowup(false);

      if (onTasksCreated) {
        onTasksCreated();
      }

      setTimeout(() => setSuccess(false), 3000);
    } catch (err) {
      setError("Failed to create tasks.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ marginBottom: "2rem" }}>
      <h2>Task Guidance</h2>
      <p style={{ color: "#666", marginBottom: "1rem" }}>
        Tell MoodStudy what is going on, and it will help you decide what to do
        first.
      </p>

      <form onSubmit={handleExtract}>
        <textarea
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="Write how you're feeling and what you need to do..."
          style={{
            width: "100%",
            minHeight: "140px",
            padding: "1rem",
            fontSize: "1rem",
            border: "2px solid #ddd",
            borderRadius: "8px",
            fontFamily: "inherit",
            resize: "vertical",
          }}
          disabled={loading}
        />

        <button
          type="submit"
          disabled={loading || !text.trim()}
          style={{
            marginTop: "1rem",
            padding: "0.75rem 2rem",
            fontSize: "1rem",
            backgroundColor: "#28a745",
            color: "white",
            border: "none",
            borderRadius: "8px",
            cursor: loading ? "not-allowed" : "pointer",
            opacity: loading || !text.trim() ? 0.6 : 1,
          }}
        >
          {loading ? "Thinking..." : "Help Me Decide"}
        </button>
      </form>

      {error && (
        <div style={{ marginTop: "1rem", color: "#f44336" }}>{error}</div>
      )}

      {success && (
        <div
          style={{
            marginTop: "1rem",
            color: "#155724",
            backgroundColor: "#d4edda",
            padding: "1rem",
            borderRadius: "8px",
          }}
        >
          ✓ Tasks created successfully!
        </div>
      )}

      {message && (
        <div
          style={{
            marginTop: "2rem",
            padding: "1rem",
            backgroundColor: "#f4f8ff",
            border: "1px solid #d6e4ff",
            borderRadius: "10px",
            fontSize: "1rem",
            lineHeight: "1.6",
          }}
        >
          {message}
        </div>
      )}

      {needsFollowup && followupQuestions.length > 0 && (
        <div
          style={{
            marginTop: "1rem",
            padding: "1rem",
            backgroundColor: "#fff3cd",
            border: "1px solid #ffe69c",
            borderRadius: "10px",
          }}
        >
          <strong>Before I decide, please answer these:</strong>
          <ul style={{ marginTop: "0.75rem" }}>
            {followupQuestions.map((question, index) => (
              <li key={index} style={{ marginBottom: "0.5rem" }}>
                {question}
              </li>
            ))}
          </ul>

          <textarea
            value={answers}
            onChange={(e) => setAnswers(e.target.value)}
            placeholder="Type your answers here..."
            style={{
              width: "100%",
              minHeight: "120px",
              marginTop: "1rem",
              padding: "1rem",
              fontSize: "1rem",
              border: "2px solid #ddd",
              borderRadius: "8px",
              fontFamily: "inherit",
              resize: "vertical",
            }}
            disabled={loading}
          />

          <button
            onClick={handleDecide}
            disabled={loading}
            style={{
              marginTop: "1rem",
              padding: "0.75rem 2rem",
              fontSize: "1rem",
              backgroundColor: "#6f42c1",
              color: "white",
              border: "none",
              borderRadius: "8px",
              cursor: loading ? "not-allowed" : "pointer",
              opacity: loading ? 0.6 : 1,
            }}
          >
            {loading ? "Deciding..." : "Submit Answers"}
          </button>
        </div>
      )}

      {firstTask && !needsFollowup && (
        <div
          style={{
            marginTop: "1rem",
            padding: "1rem",
            backgroundColor: "#fff3cd",
            border: "1px solid #ffe69c",
            borderRadius: "10px",
          }}
        >
          <strong>What you should do first:</strong> {firstTask}
        </div>
      )}

      {reason && !needsFollowup && (
        <div
          style={{
            marginTop: "1rem",
            padding: "1rem",
            backgroundColor: "#f8f9fa",
            border: "1px solid #ddd",
            borderRadius: "10px",
          }}
        >
          <strong>Why:</strong> {reason}
        </div>
      )}

      {afterTask && !needsFollowup && (
        <div
          style={{
            marginTop: "1rem",
            padding: "1rem",
            backgroundColor: "#e8f5e9",
            border: "1px solid #c8e6c9",
            borderRadius: "10px",
          }}
        >
          <strong>After that:</strong> {afterTask}
        </div>
      )}

      {plan.length > 0 && !needsFollowup && (
        <div style={{ marginTop: "1.5rem" }}>
          <h3>Mini Plan</h3>
          <ol style={{ paddingLeft: "1.25rem" }}>
            {plan.map((step, index) => (
              <li key={index} style={{ marginBottom: "0.5rem" }}>
                {step}
              </li>
            ))}
          </ol>
        </div>
      )}

      {tasks.length > 0 && (
        <div style={{ marginTop: "2rem" }}>
          <h3>Detected Tasks</h3>

          <div
            style={{
              display: "flex",
              flexDirection: "column",
              gap: "1rem",
              marginBottom: "1rem",
            }}
          >
            {tasks.map((task, index) => (
              <div
                key={index}
                style={{
                  padding: "1rem",
                  border: "1px solid #ddd",
                  borderRadius: "8px",
                  backgroundColor: "#f9f9f9",
                }}
              >
                <div style={{ fontWeight: "bold", marginBottom: "0.5rem" }}>
                  {task.title}
                </div>

                <div style={{ fontSize: "0.9rem", color: "#666" }}>
                  Priority: <strong>{task.priority}</strong> | Category:{" "}
                  <strong>{task.category}</strong>
                </div>
              </div>
            ))}
          </div>

          {!needsFollowup && (
            <button
              onClick={handleCreateTasks}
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
              {loading ? "Creating..." : `Create ${tasks.length} Tasks`}
            </button>
          )}
        </div>
      )}
    </div>
  );
}

export default TaskExtractor;
