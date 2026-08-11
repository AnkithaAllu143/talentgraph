const BASE_URL = import.meta.env.VITE_API_URL || "http://localhost:8000";

async function request(path, options = {}) {
  let res;
  try {
    res = await fetch(`${BASE_URL}${path}`, {
      headers: { "Content-Type": "application/json" },
      ...options,
    });
  } catch (err) {
    throw new ApiError("Could not reach the TalentGraph server. Is the backend running?", 0);
  }
  if (!res.ok) {
    let detail = `Request failed (${res.status})`;
    try {
      const body = await res.json();
      if (body.detail) detail = body.detail;
    } catch {
      /* ignore parse errors */
    }
    throw new ApiError(detail, res.status);
  }
  return res.json();
}

export class ApiError extends Error {
  constructor(message, status) {
    super(message);
    this.status = status;
  }
}

export const api = {
  health: () => request("/api/health"),
  listPeople: () => request("/api/people"),
  getPerson: (id) => request(`/api/people/${id}`),
  getNeighborhood: (id) => request(`/api/people/${id}/neighborhood`),
  connectionPath: (aId, bId) => request(`/api/people/connection/${aId}/${bId}`),
  listProjects: () => request("/api/projects"),
  getProject: (id) => request(`/api/projects/${id}`),
  matchCandidates: (id) => request(`/api/projects/${id}/candidates`),
  skillGaps: (id, selectedPersonIds) =>
    request(`/api/projects/${id}/skill-gaps`, {
      method: "POST",
      body: JSON.stringify({ selected_person_ids: selectedPersonIds }),
    }),
  listSkills: () => request("/api/skills"),
};
