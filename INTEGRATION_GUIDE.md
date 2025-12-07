# Frontend-Backend Integration Guide

## ✅ Integration Complete!

The frontend is now fully integrated with the FastAPI backend.

## What Was Integrated

### 1. **API Service Layer** (`lib/api.ts`)
- Created comprehensive API client with all endpoints
- JWT token management (stored in localStorage)
- Automatic token injection in requests
- Error handling

### 2. **Authentication**
- ✅ Signup page → calls `/api/auth/register`
- ✅ Login page → calls `/api/auth/login`
- ✅ Auto-check authentication on app load
- ✅ Token stored in localStorage
- ✅ Logout clears token and state

### 3. **Store Integration**
- ✅ Tasks: Create, Update, Delete, Toggle sync with API
- ✅ Focus Sessions: Create syncs with API
- ✅ Auto-sync on app load (loads all data from backend)
- ✅ Fallback to local state if API fails

### 4. **Data Sync** (`lib/store-sync.ts`)
- Automatically syncs all data on login:
  - Tasks
  - Habits
  - Goals & Milestones
  - Focus Sessions
  - Distractions
  - Challenges
  - Time Blocks
  - Notifications
  - Analytics

## How It Works

1. **On App Load:**
   - Checks if user has valid token
   - If yes, fetches user info and syncs all data
   - If no, shows login page

2. **On Actions:**
   - User actions (create task, etc.) call API
   - Store updates optimistically
   - If API fails, falls back to local state

3. **Authentication Flow:**
   - Signup/Login → Get JWT token → Store in localStorage
   - All subsequent requests include token in Authorization header
   - Logout → Clear token and reset state

## Environment Setup

Create `.env.local` in the project root:
```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api
```

## Testing the Integration

1. **Start Backend:**
```bash
cd backend
python run.py
```

2. **Start Frontend:**
```bash
npm run dev
```

3. **Test Flow:**
   - Register a new user
   - Login
   - Create tasks, habits, goals
   - Check backend database - data should be saved
   - Refresh page - data should persist

## API Endpoints Used

- `POST /api/auth/register` - User registration
- `POST /api/auth/login` - User login
- `GET /api/auth/me` - Get current user
- `GET /api/tasks/` - Get all tasks
- `POST /api/tasks/` - Create task
- `PUT /api/tasks/{id}` - Update task
- `DELETE /api/tasks/{id}` - Delete task
- `GET /api/analytics/` - Get analytics
- And more...

## Next Steps (Optional Enhancements)

1. Add loading states during API calls
2. Add error toasts/notifications
3. Implement optimistic updates with rollback
4. Add retry logic for failed requests
5. Implement real-time sync (WebSockets)
6. Add offline support with service workers

## Notes

- The integration uses optimistic updates (UI updates immediately)
- API failures fall back to local state
- All sensitive operations require authentication
- Token expires after 30 minutes (configurable in backend)


