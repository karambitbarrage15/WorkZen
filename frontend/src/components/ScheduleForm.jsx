import React, { useState } from "react";

export default function ScheduleForm({ onCreate, disabled }) {
  const [title, setTitle] = useState("");
  const [goal, setGoal] = useState("");
  const [duration, setDuration] = useState("50");
  const [submitting, setSubmitting] = useState(false);
  const [fieldErrors, setFieldErrors] = useState({});
  const [formBanner, setFormBanner] = useState("");

  async function handleSubmit(event) {
    event.preventDefault();
    setFieldErrors({});
    setFormBanner("");

    const trimmedDuration = duration.trim();
    const parsedDuration = Number(trimmedDuration);
    const localErrors = {};
    if (!title.trim()) {
      localErrors.title = "Title must not be blank.";
    }
    if (
      !trimmedDuration ||
      !Number.isInteger(parsedDuration) ||
      parsedDuration <= 0
    ) {
      localErrors.duration = "Duration must be a positive whole number of minutes.";
    }
    if (Object.keys(localErrors).length > 0) {
      setFieldErrors(localErrors);
      return;
    }

    setSubmitting(true);
    try {
      await onCreate({
        title: title.trim(),
        goal: goal.trim(),
        duration: parsedDuration,
      });
      setTitle("");
      setGoal("");
      setDuration("50");
    } catch (normalizedError) {
      if (normalizedError.kind === "validation") {
        setFieldErrors(normalizedError.fieldErrors || {});
        setFormBanner(normalizedError.message);
      } else {
        setFormBanner(normalizedError.message || "Could not schedule session.");
      }
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <section className="card" aria-labelledby="schedule-heading">
      <h2 id="schedule-heading">Schedule a Deep Work Session</h2>
      <form className="schedule-form" onSubmit={handleSubmit} noValidate>
        <div className="form-grid">
          <div className="field">
            <label htmlFor="session-title">
              Title <span aria-hidden="true">*</span>
            </label>
            <input
              id="session-title"
              name="title"
              type="text"
              placeholder="e.g., Implement API endpoints"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              disabled={disabled || submitting}
              aria-invalid={Boolean(fieldErrors.title)}
            />
            {fieldErrors.title && (
              <p className="field-error" role="alert">
                {fieldErrors.title}
              </p>
            )}
          </div>

          <div className="field">
            <label htmlFor="session-duration">
              Duration (minutes) <span aria-hidden="true">*</span>
            </label>
            <input
              id="session-duration"
              name="duration"
              type="number"
              min="1"
              step="1"
              value={duration}
              onChange={(e) => setDuration(e.target.value)}
              disabled={disabled || submitting}
              aria-invalid={Boolean(fieldErrors.duration)}
            />
            {fieldErrors.duration && (
              <p className="field-error" role="alert">
                {fieldErrors.duration}
              </p>
            )}
          </div>
        </div>

        <div className="field">
          <label htmlFor="session-goal">Goal (optional)</label>
          <input
            id="session-goal"
            name="goal"
            type="text"
            placeholder="e.g., Complete routes and unit tests"
            value={goal}
            onChange={(e) => setGoal(e.target.value)}
            disabled={disabled || submitting}
            aria-invalid={Boolean(fieldErrors.goal)}
          />
          {fieldErrors.goal && (
            <p className="field-error" role="alert">
              {fieldErrors.goal}
            </p>
          )}
        </div>

        {formBanner && (
          <p className="inline-alert" role="alert">
            {formBanner}
          </p>
        )}

        <div className="form-actions">
          <button
            type="submit"
            className="btn btn-primary"
            disabled={disabled || submitting}
          >
            {submitting ? "Scheduling..." : "Schedule Session"}
          </button>
        </div>
      </form>
    </section>
  );
}
