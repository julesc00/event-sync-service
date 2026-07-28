import { useState, useCallback, useEffect } from "react";
import axios from "axios";

export interface Meeting {
  id: string;
  title: string;
  scheduled_at: string;
  location?: string;
  organizer?: string;
  attendees: string[];
  description?: string;
  duration_minutes?: string;
  internal_meeting?: string;
  sources: string[];
  crm_data?: Record<string, unknown>;
  calendar_data?: Record<string, unknown>;
  conflicts: string[];
  created_at: string;
  updated_at: string;
}

export interface MeetingsResponse {
  items: Meeting[];
  next_cursor?: string;
  has_more: boolean;
  total_items: number;
}

export function useEvents() {
  const [meetings, setMeetings] = useState<Meeting[]>([]);
  const [cursor, setCursor] = useState<string | null>(null);
  const [hasMore, setHasMore] = useState(false);
  const [totalItems, setTotalItems] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);

  const apiUrl =
    process.env.NEXT_PUBLIC_API_URL ||
    (typeof window !== "undefined" &&
    ["localhost", "127.0.0.1"].includes(window.location.hostname)
      ? "http://localhost:8000"
      : "");

  const fetchMeetings = useCallback(
    async (pageSize: number = 20, nextCursor?: string) => {
      try {
        setLoading(true);
        setError(null);

        const params = new URLSearchParams();
        params.append("limit", pageSize.toString());
        if (nextCursor) {
          params.append("cursor", nextCursor);
        }

        const response = await axios.get<MeetingsResponse>(
          `${apiUrl}/api/v1/meetings?${params}`,
          {
            timeout: 10000,
          }
        );

        if (nextCursor) {
          setMeetings((prev) => [...prev, ...response.data.items]);
        } else {
          setMeetings(response.data.items);
        }

        setCursor(response.data.next_cursor || null);
        setHasMore(response.data.has_more);
        setTotalItems(response.data.total_items);
      } catch (err) {
        const message =
          err instanceof Error ? err.message : "Failed to fetch meetings";
        setError(message);
        console.error("Error fetching meetings:", err);
      } finally {
        setLoading(false);
      }
    },
    [apiUrl]
  );

  useEffect(() => {
    fetchMeetings();
  }, [fetchMeetings]);

  const loadMore = useCallback(() => {
    if (cursor && hasMore && !loading) {
      fetchMeetings(20, cursor);
    }
  }, [cursor, hasMore, loading, fetchMeetings]);

  return {
    meetings,
    cursor,
    hasMore,
    totalItems,
    loading,
    error,
    loadMore,
    refetch: () => fetchMeetings(),
  };
}
