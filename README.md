# Weather-Aware Truck Routing

A web app that helps a truck driver pick the safest route. Enter the origin, destination, departure time and load weight. The app finds 3 truck routes, checks the weather at each point for the time the truck will be there, and recommends the best route.

Live app: https://weather-aware-truck-routing-indol.vercel.app

## Features

- 3 truck route options on a map
- Weather checkpoints every 10, 25 or 50 miles, each with its ETA
- Risk level per checkpoint: Low, Moderate, High, Severe or No Travel
- Recommended route with a summary of risky miles, distance and time
- Weather heatmap along the routes with a 0-48 hour slider

## Tech

- Backend: Django, Django REST Framework (no database)
- Frontend: React, Vite, React Leaflet
- Routing and geocoding: OpenRouteService (`driving-hgv` profile)
- Weather: Open-Meteo
- Hosting: Vercel, one project for `frontend` and one for `backend`

## Run it locally

You need Python 3.13, Node 24 and a free [OpenRouteService](https://openrouteservice.org) key.

Backend (PowerShell):

```powershell
cd backend
python -m venv venv
.\venv\Scripts\Activate.ps1
pip install -r requirements.txt
copy .env.example .env
python manage.py runserver
```

Put your key in `backend/.env` as `ORS_API_KEY` before starting the server.

Frontend, in a second terminal:

```powershell
cd frontend
npm install
npm run dev
```

Open http://localhost:5173.

Tests:

```powershell
cd backend
python manage.py test planner
```

## How it works

1. React sends the trip to `POST /api/plan/`.
2. Django turns the two places into coordinates and gets 3 truck routes.
3. Each route is split into checkpoints. ETA = departure + total time x (distance so far / total distance).
4. Weather for all checkpoints is fetched for the hour of each ETA.
5. `risk.py` gives every checkpoint a risk from 0 (Low) to 4 (No Travel).
6. `recommend.py` ranks the routes and the best one is returned as recommended.
7. React then asks `POST /api/heatmap/` for 49 hours of weather scores around the routes.

| File | Job |
| --- | --- |
| `backend/planner/risk.py` | Weather and load rules |
| `backend/planner/recommend.py` | Route summary and ranking |
| `backend/planner/checkpoints.py` | Checkpoints and ETAs |
| `backend/planner/grid.py` | Heatmap cells around the routes |
| `backend/planner/services/` | Calls to OpenRouteService and Open-Meteo |
| `frontend/src/components/` | Form, route list, map, heatmap and slider |

## Decisions and trade-offs

- **3 routes:** OpenRouteService only gives alternative routes for trips under 100 km. So for every trip I make two detours through points left and right of the midpoint. Points are moved to the nearest road first. Duplicate routes are skipped.
- **No Travel in the ranking:** the spec ranks by Severe miles first and does not mention No Travel. I rank by fewest No Travel miles before that. If even the best route has No Travel miles, the app shows a warning.
- **Ranking order:** No Travel miles, Severe miles, High miles, average risk, then time. A slightly safer route can win even if it takes longer.
- **Shared limits:** the spec lists values like 0.25 in/hr in two levels. I use the higher level. Exactly 1.00 in/hr of rain or 3.0 in/hr of snow is Severe, because No Travel starts above them.
- **Missing weather:** shown as Unknown in grey and ranked like High, so a gap in the data never looks safe.
- **Wind:** sustained wind speed, not gusts.
- **Heatmap:** shows weather only, without the load rules. All 49 hours come in one response, so the slider never waits for the network. Each grid cell is one pixel of a small image that the browser stretches and blends.
- **Slider:** hour 0 is the departure time, so it shows the weather during the trip.

## Limits

- Places are searched in the US only.
- The free Open-Meteo plan allows 600 points a minute and a long trip uses about 220. Forecasts are cached for 30 minutes to help with this.
- Departure can be at most 12 days ahead, because the forecast covers 16 days.
- The ETA assumes a steady speed and no rest stops.
