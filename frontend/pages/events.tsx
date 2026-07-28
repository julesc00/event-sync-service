import React from "react";
import type { NextPage } from "next";
import { useEvents, type Meeting } from "@/hooks/useEvents";
import styles from "@/styles/events.module.css";

const EventsPage: NextPage = () => {
  const { meetings, hasMore, totalItems, loading, error, loadMore } =
    useEvents();

  const formatDate = (dateString: string) => {
    return new Date(dateString).toLocaleDateString("en-US", {
      year: "numeric",
      month: "short",
      day: "numeric",
      hour: "2-digit",
      minute: "2-digit",
    });
  };

  const formatSources = (sources: string[]) => {
    return sources.map((s) => (s === "crm" ? "CRM" : "Calendar")).join(" + ");
  };

  return (
    <div className={styles.container}>
      <header className={styles.header}>
        <h1>📅 Reconciled Meetings</h1>
        <p>
          Unified view of client meetings from CRM and Calendar systems. Total:{" "}
          <strong>{totalItems}</strong>
        </p>
      </header>

      {error && (
        <div className={styles.alert} style={{ color: "#d32f2f" }}>
          ❌ Error: {error}
        </div>
      )}

      <div className={styles.listContainer}>
        {meetings.length === 0 && !loading && (
          <div className={styles.emptyState}>No meetings found.</div>
        )}

        {meetings.map((meeting: Meeting) => (
          <div key={meeting.id} className={styles.meetingCard}>
            <div className={styles.cardHeader}>
              <h3>{meeting.title}</h3>
              <span className={styles.source}>{formatSources(meeting.sources)}</span>
            </div>

            <div className={styles.cardBody}>
              <div className={styles.row}>
                <span className={styles.label}>📍 Location:</span>
                <span>{meeting.location || "N/A"}</span>
              </div>

              <div className={styles.row}>
                <span className={styles.label}>📅 Time:</span>
                <span>{formatDate(meeting.scheduled_at)}</span>
              </div>

              {meeting.organizer && (
                <div className={styles.row}>
                  <span className={styles.label}>👤 Organizer:</span>
                  <span>{meeting.organizer}</span>
                </div>
              )}

              {meeting.attendees.length > 0 && (
                <div className={styles.row}>
                  <span className={styles.label}>👥 Attendees:</span>
                  <span>{meeting.attendees.join(", ")}</span>
                </div>
              )}

              {meeting.description && (
                <div className={styles.row}>
                  <span className={styles.label}>📝 Notes:</span>
                  <span>{meeting.description}</span>
                </div>
              )}

              {meeting.duration_minutes && (
                <div className={styles.row}>
                  <span className={styles.label}>⏱️ Duration:</span>
                  <span>{meeting.duration_minutes} minutes</span>
                </div>
              )}

              {meeting.internal_meeting && (
                <div className={styles.row}>
                  <span className={styles.label}>🏢 Type:</span>
                  <span>
                    {meeting.internal_meeting === "Yes" ? "Internal" : "Client"}
                  </span>
                </div>
              )}
            </div>

            {meeting.conflicts.length > 0 && (
              <div className={styles.conflicts}>
                <h4>⚠️ Conflicts Detected ({meeting.conflicts.length})</h4>
                <ul>
                  {meeting.conflicts.map((conflict, idx) => (
                    <li key={idx}>{conflict}</li>
                  ))}
                </ul>
              </div>
            )}

            <div className={styles.sources}>
              {meeting.sources.includes("crm") && meeting.crm_data && (
                <details>
                  <summary>CRM Source</summary>
                  <pre>{JSON.stringify(meeting.crm_data, null, 2)}</pre>
                </details>
              )}
              {meeting.sources.includes("calendar") && meeting.calendar_data && (
                <details>
                  <summary>Calendar Source</summary>
                  <pre>{JSON.stringify(meeting.calendar_data, null, 2)}</pre>
                </details>
              )}
            </div>
          </div>
        ))}
      </div>

      {loading && (
        <div className={styles.loading}>
          <p>Loading meetings...</p>
          <div className={styles.spinner}></div>
        </div>
      )}

      {hasMore && (
        <div className={styles.loadMoreContainer}>
          <button
            onClick={loadMore}
            disabled={loading}
            className={styles.loadMoreButton}
          >
            {loading ? "Loading..." : "Load More"}
          </button>
        </div>
      )}

      {!hasMore && meetings.length > 0 && (
        <div className={styles.endMessage}>✓ All meetings loaded</div>
      )}
    </div>
  );
};

export default EventsPage;
