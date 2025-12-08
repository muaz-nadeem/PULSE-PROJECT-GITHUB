import { useStore } from "./store"
import * as api from "./api"

// Sync store with backend API
export async function syncStoreWithAPI() {
  try {
    console.log("Syncing store with API...")
    // Load tasks - replace entire array
    const tasks = (await api.tasksAPI.getAll()) as any[]
    useStore.setState({
      tasks: tasks.map((task: any) => ({
        id: task.id,
        title: task.title,
        description: task.description || "",
        priority: task.priority,
        timeEstimate: task.time_estimate || 30,
        completed: task.completed || false,
        createdAt: new Date(task.created_at),
        category: task.category,
        dueDate: task.due_date ? new Date(task.due_date).toISOString().split("T")[0] : undefined,
        focusMode: task.focus_mode || false,
      })),
    })

    // Load habits
    const habits = (await api.habitsAPI.getAll()) as any[]
    habits.forEach((habit: any) => {
      const existingHabit = useStore.getState().habits.find((h) => h.id === habit.id)
      if (!existingHabit) {
        useStore.setState((state) => ({
          habits: [
            ...state.habits,
            {
              ...habit,
              createdAt: new Date(habit.created_at),
              completedDates: habit.completed_dates || [],
            },
          ],
        }))
      }
    })

    // Load goals
    const goals = (await api.goalsAPI.getAll()) as any[]
    goals.forEach((goal: any) => {
      const existingGoal = useStore.getState().goals.find((g) => g.id === goal.id)
      if (!existingGoal) {
        useStore.setState((state) => ({
          goals: [
            ...state.goals,
            {
              ...goal,
              createdAt: new Date(goal.created_at),
              targetDate: goal.target_date,
              milestones: (goal.milestones || []).map((m: any) => ({
                ...m,
                dueDate: m.due_date,
                completedDate: m.completed_date,
              })),
            },
          ],
        }))
      }
    })

    // Load focus sessions
    const sessions = (await api.focusSessionsAPI.getAll()) as any[]
    sessions.forEach((session: any) => {
      const existingSession = useStore.getState().focusSessions.find((s) => s.id === session.id)
      if (!existingSession) {
        useStore.setState((state) => ({
          focusSessions: [
            ...state.focusSessions,
            {
              ...session,
              date: new Date(session.date),
            },
          ],
        }))
      }
    })

    // Load analytics
    const analyticsData = (await api.analyticsAPI.get()) as any
    useStore.setState({
      analytics: {
        totalFocusHours: analyticsData.totalFocusHours || 0,
        totalFocusTime: analyticsData.totalFocusTime || 0,
        tasksCompletedToday: analyticsData.tasksCompletedToday || 0,
        tasksCompletedThisWeek: analyticsData.tasksCompletedThisWeek || 0,
        averageFocusTime: analyticsData.averageFocusTime || 0,
        streakDays: analyticsData.streakDays || 0,
        tasksCompleted: analyticsData.tasksCompleted || 0,
        focusSessions: [],
      }
    })

    // Load distractions
    const distractions = (await api.distractionsAPI.getAll()) as any[]
    distractions.forEach((distraction: any) => {
      const existing = useStore.getState().distractions.find((d) => d.id === distraction.id)
      if (!existing) {
        useStore.setState((state) => ({
          distractions: [
            ...state.distractions,
            {
              ...distraction,
              date: new Date(distraction.date),
              focusSessionId: distraction.focus_session_id,
            },
          ],
        }))
      }
    })

    // Load challenges
    const challenges = (await api.challengesAPI.getAll()) as any[]
    challenges.forEach((challenge: any) => {
      const existing = useStore.getState().challenges.find((c) => c.id === challenge.id)
      if (!existing) {
        useStore.setState((state) => ({
          challenges: [
            ...state.challenges,
            {
              ...challenge,
              startDate: new Date(challenge.start_date),
              endDate: new Date(challenge.end_date),
            },
          ],
        }))
      }
    })

    // Load time blocks
    const timeBlocks = (await api.timeBlocksAPI.getAll()) as any[]
    timeBlocks.forEach((block: any) => {
      const existing = useStore.getState().timeBlocks.find((b) => b.id === block.id)
      if (!existing) {
        useStore.setState((state) => ({
          timeBlocks: [
            ...state.timeBlocks,
            {
              ...block,
              taskId: block.task_id,
            },
          ],
        }))
      }
    })

    // Load notifications
    const notifications = (await api.notificationsAPI.getAll()) as any[]
    notifications.forEach((notification: any) => {
      const existing = useStore.getState().notifications.find((n) => n.id === notification.id)
      if (!existing) {
        useStore.setState((state) => ({
          notifications: [
            ...state.notifications,
            {
              ...notification,
              timestamp: new Date(notification.timestamp),
              actionUrl: notification.action_url,
            },
          ],
        }))
      }
    })
  } catch (error) {
    console.error("Error syncing store with API:", error)
    throw error // Re-throw to allow caller to handle
  }
}

