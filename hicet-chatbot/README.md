# HICET Campus Assistant (React frontend)

## 1. Allow the frontend in your FastAPI backend (server.py)
Add after `app = FastAPI()`:

    from fastapi.middleware.cors import CORSMiddleware
    app.add_middleware(
        CORSMiddleware,
        allow_origins=["http://localhost:5173"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

Run the backend:  `uvicorn server:app --reload --port 8000`

## 2. Run the frontend
    npm install
    npm run dev        # http://localhost:5173

Change the backend address in `.env` (VITE_API_URL).

## Login rules
- Student: digits only before @hicet.ac.in  (21104012@hicet.ac.in)
- Staff: letters mixed with digits before @hicet.ac.in  (rajesh23@hicet.ac.in)

## Google sign-in setup
1. console.cloud.google.com -> APIs & Services -> Credentials -> Create OAuth client ID (Web application).
2. Authorized JavaScript origins: http://localhost:5173
3. Put the client ID in `.env`:  VITE_GOOGLE_CLIENT_ID=xxxx.apps.googleusercontent.com
4. Restart `npm run dev`.
