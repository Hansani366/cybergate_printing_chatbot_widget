// Admin API calls. A 401 sends the user to the login page.

import { ApiError, api } from "./api";

export async function adminApi<T>(path: string, init: RequestInit = {}): Promise<T> {
  try {
    return await api<T>(path, init);
  } catch (err) {
    if (err instanceof ApiError && err.status === 401 && typeof window !== "undefined") {
      // A full page load clears the data held in memory.
      // eslint-disable-next-line @next/next/no-location-assign-relative-destination
      window.location.assign(`/admin/login?reason=${err.code}`);
    }
    throw err;
  }
}
