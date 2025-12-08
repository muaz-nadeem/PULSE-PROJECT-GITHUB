const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000/api"

// Get auth token from localStorage
function getToken(): string | null {
  if (typeof window !== "undefined") {
    return localStorage.getItem("auth_token")
  }
  return null
}

// Set auth token in localStorage
function setToken(token: string): void {
  if (typeof window !== "undefined") {
    localStorage.setItem("auth_token", token)
  }
}

// Remove auth token
function removeToken(): void {
  if (typeof window !== "undefined") {
    localStorage.removeItem("auth_token")
  }
}

// API request helper
async function apiRequest<T>(
  endpoint: string,
  options: RequestInit = {}
): Promise<T> {
  const token = getToken()
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(options.headers as Record<string, string>),
  }

  if (token) {
    headers.Authorization = `Bearer ${token}`
  }

  try {
    const response = await fetch(`${API_BASE_URL}${endpoint}`, {
      ...options,
      headers,
    })

    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: response.statusText }))
      throw new Error(error.detail || `HTTP error! status: ${response.status}`)
    }

    return response.json()
  } catch (error: any) {
    if (error.message === "Failed to fetch" || error.name === "TypeError") {
      throw new Error("Cannot connect to server. Please make sure the backend is running on http://localhost:8000")
    }
    throw error
  }
}

// Auth API
export const authAPI = {
  register: async (email: string, name: string, password: string) => {
    try {
      const data = await apiRequest<{ access_token: string; token_type: string }>("/auth/register", {
        method: "POST",
        body: JSON.stringify({ email, name, password }),
      })
      setToken(data.access_token)
      return data
    } catch (error: any) {
      // Provide more helpful error messages
      if (error.message.includes("already registered")) {
        throw new Error("This email is already registered. Please login instead.")
      }
      throw error
    }
  },

  login: async (email: string, password: string) => {
    try {
      const formData = new FormData()
      formData.append("username", email)
      formData.append("password", password)

      const response = await fetch(`${API_BASE_URL}/auth/login`, {
        method: "POST",
        body: formData,
      })

      if (!response.ok) {
        const error = await response.json().catch(() => ({ detail: response.statusText }))
        if (response.status === 401) {
          throw new Error("Invalid email or password. Please check your credentials.")
        }
        throw new Error(error.detail || `HTTP error! status: ${response.status}`)
      }

      const data = await response.json()
      setToken(data.access_token)
      return data
    } catch (error: any) {
      if (error.message === "Failed to fetch" || error.name === "TypeError") {
        throw new Error("Cannot connect to server. Please make sure the backend is running on http://localhost:8000")
      }
      throw error
    }
  },

  getCurrentUser: async () => {
    return apiRequest("/auth/me")
  },

  logout: () => {
    removeToken()
  },
}

// Users API
export const usersAPI = {
  getCurrentUser: () => apiRequest("/users/me"),
  updateCurrentUser: (updates: any) =>
    apiRequest("/users/me", { method: "PUT", body: JSON.stringify(updates) }),
}

// Tasks API
export const tasksAPI = {
  getAll: () => apiRequest("/tasks/"),
  create: (task: any) => apiRequest("/tasks/", { method: "POST", body: JSON.stringify(task) }),
  update: (id: string, updates: any) =>
    apiRequest(`/tasks/${id}`, { method: "PUT", body: JSON.stringify(updates) }),
  delete: (id: string) => apiRequest(`/tasks/${id}`, { method: "DELETE" }),
}

// Habits API
export const habitsAPI = {
  getAll: () => apiRequest("/habits/"),
  create: (habit: any) => apiRequest("/habits/", { method: "POST", body: JSON.stringify(habit) }),
  update: (id: string, updates: any) =>
    apiRequest(`/habits/${id}`, { method: "PUT", body: JSON.stringify(updates) }),
  delete: (id: string) => apiRequest(`/habits/${id}`, { method: "DELETE" }),
  toggle: (id: string, date: string) =>
    apiRequest(`/habits/${id}/toggle?date=${date}`, { method: "POST" }),
}

// Goals API
export const goalsAPI = {
  getAll: () => apiRequest("/goals/"),
  create: (goal: any) => apiRequest("/goals/", { method: "POST", body: JSON.stringify(goal) }),
  update: (id: string, updates: any) =>
    apiRequest(`/goals/${id}`, { method: "PUT", body: JSON.stringify(updates) }),
  delete: (id: string) => apiRequest(`/goals/${id}`, { method: "DELETE" }),
  addMilestone: (goalId: string, milestone: any) =>
    apiRequest(`/goals/${goalId}/milestones`, { method: "POST", body: JSON.stringify(milestone) }),
  toggleMilestone: (goalId: string, milestoneId: string) =>
    apiRequest(`/goals/${goalId}/milestones/${milestoneId}`, { method: "PUT" }),
}

// Focus Sessions API
export const focusSessionsAPI = {
  getAll: () => apiRequest("/focus-sessions/"),
  create: (session: any) =>
    apiRequest("/focus-sessions/", { method: "POST", body: JSON.stringify(session) }),
}

// Distractions API
export const distractionsAPI = {
  getAll: () => apiRequest("/distractions/"),
  create: (distraction: any) =>
    apiRequest("/distractions/", { method: "POST", body: JSON.stringify(distraction) }),
  delete: (id: string) => apiRequest(`/distractions/${id}`, { method: "DELETE" }),
}

// Challenges API
export const challengesAPI = {
  getAll: () => apiRequest("/challenges/"),
  create: (challenge: any) =>
    apiRequest("/challenges/", { method: "POST", body: JSON.stringify(challenge) }),
}

// Analytics API
export const analyticsAPI = {
  get: () => apiRequest("/analytics/"),
}

// Time Blocks API
export const timeBlocksAPI = {
  getAll: (date?: string) => apiRequest(`/time-blocks/${date ? `?date=${date}` : ""}`),
  create: (timeBlock: any) =>
    apiRequest("/time-blocks/", { method: "POST", body: JSON.stringify(timeBlock) }),
  createBatch: (timeBlocks: any[]) =>
    apiRequest("/time-blocks/batch", { method: "POST", body: JSON.stringify(timeBlocks) }),
  update: (id: string, updates: any) =>
    apiRequest(`/time-blocks/${id}`, { method: "PUT", body: JSON.stringify(updates) }),
  delete: (id: string) => apiRequest(`/time-blocks/${id}`, { method: "DELETE" }),
}

// Notifications API
export const notificationsAPI = {
  getAll: () => apiRequest("/notifications/"),
  create: (notification: any) =>
    apiRequest("/notifications/", { method: "POST", body: JSON.stringify(notification) }),
  markRead: (id: string) => apiRequest(`/notifications/${id}/read`, { method: "PUT" }),
}

// Reports API
export const reportsAPI = {
  getWeekly: () => apiRequest("/reports/weekly"),
  getMonthly: () => apiRequest("/reports/monthly"),
}

// Team API
export const teamAPI = {
  getMembers: () => apiRequest("/team/members"),
  addMember: (member: any) =>
    apiRequest("/team/members", { method: "POST", body: JSON.stringify(member) }),
}

// Activity Tracking API
export const activityAPI = {
  createTabActivities: (activities: any[]) =>
    apiRequest("/activity/tabs", { method: "POST", body: JSON.stringify({ activities }) }),
  getTabActivities: (date?: string) =>
    apiRequest(`/activity/tabs${date ? `?date_filter=${date}` : ""}`),
  createYouTubeWatch: (watch: any) =>
    apiRequest("/activity/youtube", { method: "POST", body: JSON.stringify(watch) }),
  getYouTubeHistory: (date?: string) =>
    apiRequest(`/activity/youtube${date ? `?date_filter=${date}` : ""}`),
  getStats: (startDate?: string, endDate?: string) => {
    const params = new URLSearchParams();
    if (startDate) params.append("start_date", startDate);
    if (endDate) params.append("end_date", endDate);
    return apiRequest(`/activity/stats?${params.toString()}`);
  },
}

// Mood API
export const moodAPI = {
  create: (mood: any) => apiRequest("/mood/", { method: "POST", body: JSON.stringify(mood) }),
  getAll: (startDate?: string, endDate?: string) => {
    const params = new URLSearchParams();
    if (startDate) params.append("start_date", startDate);
    if (endDate) params.append("end_date", endDate);
    return apiRequest(`/mood/?${params.toString()}`);
  },
  getPatterns: (days: number = 30) => apiRequest(`/mood/patterns?days=${days}`),
  getToday: () => apiRequest("/mood/today"),
}

// AI Scheduling API
export const aiAPI = {
  generateSchedule: (date?: string) =>
    apiRequest("/ai/generate-schedule", {
      method: "POST",
      body: JSON.stringify({ date: date || new Date().toISOString().split("T")[0] }),
    }),
}

