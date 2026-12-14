# Weather-Aware Truck Routing 🚛🌦️

A full-stack application that helps truck drivers and fleet operators evaluate routes using weather forecasts, road conditions, and load-aware risk analysis.

The application generates available truck routes, evaluates weather conditions along route checkpoints, calculates risk levels, and recommends a suitable route based on safety and travel efficiency.

## 🌐 Live Demo

- **Frontend:** https://weather-aware-truck-routing-rust.vercel.app/
- **Backend API:** https://weather-aware-truck-routing-nvvx.onrender.com
- **GitHub Repository:** https://github.com/Kapilgaurang/weather-aware-truck-routing

## ✨ Features

- **Route Planning:** Enter origin, destination, departure time, and truck load weight.
- **Multiple Route Options:** Retrieve available alternative routes from OpenRouteService.
- **Weather Forecasts:** Retrieve weather information along route checkpoints using Open-Meteo.
- **Checkpoint Analysis:** Evaluate weather conditions at configurable distance intervals.
- **Risk Assessment:** Classify wind, rain, and snow conditions into Low, Moderate, High, Severe, and No Travel levels.
- **Load-Aware Risk:** Consider truck load weight when evaluating wind-related travel risks.
- **Route Recommendation:** Compare routes based on severe-risk distance, high-risk distance, average risk, and travel time.
- **Interactive Map:** Display routes, checkpoints, and risk information geographically.
- **Weather Forecast Slider:** Explore forecast conditions across the available 0–48 hour forecast period.

## 🛠️ Technology Stack

### Frontend
- React.js
- Vite
- Tailwind CSS
- Leaflet
- React Leaflet
- Axios
- Lucide React

### Backend
- Python
- Django
- Django REST Framework
- PostgreSQL

### External APIs and Services
- OpenRouteService – Truck routing and route alternatives
- Open-Meteo – Weather forecasts
- Nominatim – Location geocoding

### Deployment and Development
- Git and GitHub
- Render – Backend hosting
- Vercel – Frontend hosting
- Postman – API testing

## 🧠 Risk Assessment Logic

The application evaluates weather conditions using the following thresholds.

| Risk Level | Wind (mph) | Rain (in/hr) | Snow (in/hr) |
|---|---:|---:|---:|
| Low | Below 25 | Below 0.10 | Below 0.5 |
| Moderate | 25–34 | 0.10–0.25 | 0.5–1.0 |
| High | 35–44 | 0.25–0.50 | 1.0–2.0 |
| Severe | 45–54 | 0.50–1.00 | 2.0–3.0 |
| No Travel | 55 or above | Above 1.00 | Above 3.0 |

### Load-Based Wind Risk Rules

- Wind speed of 55 mph or above results in No Travel for every load.
- Wind speed of 45–54 mph with a load above 30,000 lbs results in No Travel.
- Wind speed of 35–44 mph with a load above 40,000 lbs results in Severe risk.

## 🏆 Route Recommendation Logic

Available routes are compared using this priority:

1. Fewest Severe-risk miles.
2. Fewest High-risk miles.
3. Lowest average risk.
4. Shortest estimated travel time.

The recommended route is selected using these criteria.

## 🏗️ Application Architecture

The application uses a React frontend connected to a Django REST Framework backend.

1. The user enters journey details.
2. The backend geocodes the locations using Nominatim.
3. OpenRouteService provides available truck routes.
4. The backend generates checkpoints along the routes.
5. Open-Meteo provides weather forecasts for those checkpoints.
6. The risk assessment logic evaluates weather and truck load conditions.
7. The recommendation service compares the available routes.
8. The frontend displays route options, checkpoints, weather information, and recommendations on an interactive map.

## 🚀 Run Locally

### Prerequisites

- Python 3.12
- Node.js and npm
- PostgreSQL
- OpenRouteService API key

### 1. Clone the repository

```bash
git clone https://github.com/Kapilgaurang/weather-aware-truck-routing.git
cd weather-aware-truck-routing
```

### 2. Backend setup

```bash
cd backend
python -m venv venv
```

Activate the virtual environment.

**Windows PowerShell:**

```powershell
.\venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Create a `.env` file in the backend directory and configure:

```env
DJANGO_SECRET_KEY=your-secret-key
DEBUG=True
DB_NAME=your_database_name
DB_USER=your_database_user
DB_PASSWORD=your_database_password
DB_HOST=localhost
DB_PORT=5432
ORS_API_KEY=your_openrouteservice_api_key
```

Run migrations and start the backend:

```bash
python manage.py migrate
python manage.py runserver 8001
```

Backend development URL:

`http://127.0.0.1:8001/`

### 3. Frontend setup

Open another terminal:

```bash
cd frontend
npm install
```

Create a `.env` file in the frontend directory:

```env
VITE_API_URL=http://127.0.0.1:8001/api/routes/analyze/
```

Start the frontend:

```bash
npm run dev
```

Open the local URL provided by Vite.

## 🔐 Security

- Keep API keys and database credentials in environment variables.
- Never commit `.env` files or production secrets.
- Use appropriate production environment settings when deploying.

## ☁️ Deployment

- Frontend deployed on Vercel.
- Backend deployed on Render.
- PostgreSQL hosted on Render.

## 👨‍💻 Author

**Gaurang Kapil**

GitHub: https://github.com/Kapilgaurang

---

*Weather-Aware Truck Routing — making truck route planning more informed through weather intelligence and load-aware risk analysis.*
