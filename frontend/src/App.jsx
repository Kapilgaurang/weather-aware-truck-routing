
import "./App.css";
import { useState } from "react";
import axios from "axios";

import {
  MapContainer,
  TileLayer,
  Polyline,
  CircleMarker,
  Popup,
  useMap,
} from "react-leaflet";

import {
  CloudSun,
  Truck,
  MapPin,
  Navigation,
  Clock3,
  ShieldCheck,
  AlertTriangle,
  Route,
  RefreshCw,
  ArrowRight,
  Cloud,
  Wind,
  Thermometer,
} from "lucide-react";

import "leaflet/dist/leaflet.css";

const API_URL =
  import.meta.env.VITE_API_URL ||
  "http://127.0.0.1:8001/api/routes/analyze/";

const routeColors = ["#2563eb", "#9333ea", "#ea580c"];

const RISK_LEVELS = [
  "LOW",
  "MODERATE",
  "HIGH",
  "SEVERE",
  "NO_TRAVEL",
];

function FitRoutes({ routes }) {
  const map = useMap();

  if (routes.length) {
    const points = routes.flatMap((route) =>
      (route.geometry || []).map(([lng, lat]) => [lat, lng])
    );

    if (points.length) {
      map.fitBounds(points, { padding: [35, 35] });
    }
  }

  return null;
}

function riskColor(risk) {
  return {
    LOW: "#16a34a",
    MODERATE: "#eab308",
    HIGH: "#f97316",
    SEVERE: "#dc2626",
    NO_TRAVEL: "#7f1d1d",
  }[risk] || "#64748b";
}

function RiskBadge({ risk = "LOW" }) {
  return (
    <span
      className="risk-badge"
      style={{
        color: riskColor(risk),
        background: `${riskColor(risk)}18`,
      }}
    >
      {risk.replace("_", " ")}
    </span>
  );
}

// Find the closest available hourly forecast to the selected slider hour.
function getForecastAtHour(point, selectedHour) {
  const forecasts = point.forecast_hours || [];

  if (!forecasts.length) return null;

  return forecasts.reduce((closest, current) =>
    Math.abs(current.hours_from_departure - selectedHour) <
    Math.abs(closest.hours_from_departure - selectedHour)
      ? current
      : closest
  );
}

// Apply the assessment weather and truck-load risk rules.
function getForecastRisk(weather, loadWeight) {
  if (!weather) return "LOW";

  const windMph = Number(weather.wind_speed_kmh || 0) * 0.621371;
  const rainInches = Number(weather.rain_mm || 0) / 25.4;
  const snowInches = Number(weather.snowfall_cm || 0) / 2.54;

  function classifyWind(value) {
    if (value >= 55) return "NO_TRAVEL";
    if (value >= 45) return "SEVERE";
    if (value >= 35) return "HIGH";
    if (value >= 25) return "MODERATE";
    return "LOW";
  }

  function classifyRain(value) {
    if (value > 1.0) return "NO_TRAVEL";
    if (value >= 0.5) return "SEVERE";
    if (value >= 0.25) return "HIGH";
    if (value >= 0.10) return "MODERATE";
    return "LOW";
  }

  function classifySnow(value) {
    if (value > 3.0) return "NO_TRAVEL";
    if (value >= 2.0) return "SEVERE";
    if (value >= 1.0) return "HIGH";
    if (value >= 0.5) return "MODERATE";
    return "LOW";
  }

  let windRisk = classifyWind(windMph);

  // Additional assessment load-weight rules.
  if (windMph >= 55) {
    windRisk = "NO_TRAVEL";
  } else if (windMph >= 45 && loadWeight > 30000) {
    windRisk = "NO_TRAVEL";
  } else if (windMph >= 35 && windMph < 45 && loadWeight > 40000) {
    windRisk = "SEVERE";
  }

  const risks = [
    windRisk,
    classifyRain(rainInches),
    classifySnow(snowInches),
  ];

  return risks.reduce(
    (highest, current) =>
      RISK_LEVELS.indexOf(current) > RISK_LEVELS.indexOf(highest)
        ? current
        : highest,
    "LOW"
  );
}

function formatTime(value) {
  if (!value) return "—";

  return new Date(value).toLocaleTimeString([], {
    hour: "2-digit",
    minute: "2-digit",
  });
}

function App() {
  function getLocalDateTime() {
  const date = new Date(Date.now() + 24 * 60 * 60 * 1000);

  const offset = date.getTimezoneOffset() * 60000;

  return new Date(date.getTime() - offset)
    .toISOString()
    .slice(0, 16);
}
  const [form, setForm] = useState({
    origin: "Agra, India",
    destination: "Mathura, India",
    departure_time: getLocalDateTime(),
    load_weight_lb: "35000",
    checkpoint_interval_miles: "10",
  });

  const [result, setResult] = useState(null);
  const [selectedRoute, setSelectedRoute] = useState(1);
  const [forecastHour, setForecastHour] = useState(0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const update = (event) => {
    setForm({
      ...form,
      [event.target.name]: event.target.value,
    });
  };

  // Request route analysis from Django.
  const analyzeRoute = async (event) => {
    event.preventDefault();

    setLoading(true);
    setError("");
    setResult(null);
    setForecastHour(0);

    try {
      const payload = {
        ...form,
        load_weight_lb: Number(form.load_weight_lb),
        checkpoint_interval_miles: Number(
          form.checkpoint_interval_miles
        ),
        departure_time: new Date(
          form.departure_time
        ).toISOString(),
      };

      const response = await axios.post(API_URL, payload, {
        timeout: 240000,
      });

      setResult(response.data);

      setSelectedRoute(
        response.data.recommendation?.recommended_route?.route_id || 1
      );
    } catch (err) {
      console.error("Route analysis error:", err);

      setError(
        err.response?.data?.error ||
        err.response?.data?.detail ||
        err.message ||
        "Unable to analyze routes. Please try again."
      );
    } finally {
      setLoading(false);
    }
  };

  const routes = result?.routes || result?.analyzed_routes || [];

  const activeRoute =
    routes.find((route) => route.route_id === selectedRoute) ||
    routes[0];

  const recommendation =
    result?.recommendation?.recommended_route;

  const activeCheckpoints = activeRoute?.checkpoints || [];

  return (
    <div className="app-shell">

      {/* SIDEBAR */}
      <aside className="sidebar">

        <div className="brand">
          <div className="brand-icon">
            <CloudSun size={25} />
          </div>

          <div>
            <h2>StormRoute</h2>
            <p>INTELLIGENT FLEET SAFETY</p>
          </div>
        </div>

        <div className="sidebar-label">WORKSPACE</div>

        <div className="nav-item active">
          <Route size={18} />
          Route planner
        </div>

        <div className="nav-item">
          <CloudSun size={18} />
          Weather intelligence
        </div>

        <div className="nav-item">
          <ShieldCheck size={18} />
          Safety overview
        </div>

        <div className="sidebar-bottom">
          <div className="status-dot" />

          <div>
            <strong>Routing services</strong>
            <p>Connected to workspace</p>
          </div>
        </div>

      </aside>

      {/* MAIN CONTENT */}
      <main className="main-content">

        <header className="topbar">

          <div>
            <p className="eyebrow">
              FLEET OPERATIONS / ROUTE INTELLIGENCE
            </p>

            <h1>Weather-aware truck routing</h1>

            <p className="subtitle">
              Find safer journeys with forecast-driven route intelligence.
            </p>
          </div>

          <div className="live-indicator">
            <span />
            WEATHER DATA ENABLED
          </div>

        </header>

        {/* JOURNEY FORM */}
        <section className="planner-card">

          <div className="section-heading">

            <div className="heading-icon">
              <Truck size={20} />
            </div>

            <div>
              <h3>Plan your journey</h3>
              <p>
                Enter trip details to compare three weather-aware routes.
              </p>
            </div>

          </div>

          <form onSubmit={analyzeRoute}>

            <div className="form-grid">

              <label>
                Origin

                <div className="input-wrap">
                  <MapPin size={17} />

                  <input
                    name="origin"
                    value={form.origin}
                    onChange={update}
                    required
                  />
                </div>
              </label>

              <label>
                Destination

                <div className="input-wrap">
                  <Navigation size={17} />

                  <input
                    name="destination"
                    value={form.destination}
                    onChange={update}
                    required
                  />
                </div>
              </label>

              <label>
                Departure date & time

                <div className="input-wrap">
                  <Clock3 size={17} />

                  <input
                    type="datetime-local"
                    name="departure_time"
                    value={form.departure_time}
                    onChange={update}
                    required
                  />
                </div>
              </label>

              <label>
                Truck load (lbs)

                <div className="input-wrap">
                  <Truck size={17} />

                  <input
                    type="number"
                    min="0"
                    name="load_weight_lb"
                    value={form.load_weight_lb}
                    onChange={update}
                    required
                  />
                </div>
              </label>

              <label>
                Weather checkpoint interval

                <select
                  name="checkpoint_interval_miles"
                  value={form.checkpoint_interval_miles}
                  onChange={update}
                >
                  <option value="10">Every 10 miles</option>
                  <option value="25">Every 25 miles</option>
                  <option value="50">Every 50 miles</option>
                </select>
              </label>

              <div className="submit-area">

                <button type="submit" disabled={loading}>

                  {loading ? (
                    <RefreshCw className="spin" size={17} />
                  ) : (
                    <Route size={17} />
                  )}

                  {loading ? "Analyzing routes..." : "Analyze routes"}

                  {!loading && <ArrowRight size={17} />}

                </button>

              </div>

            </div>

          </form>

          {loading && (
            <div className="loading-note">
              Checking route alternatives, weather forecasts and truck safety.
              This may take a little while.
            </div>
          )}

          {error && (
            <div className="error-box">
              <AlertTriangle size={18} />
              {error}
            </div>
          )}

        </section>

        {/* ANALYSIS RESULTS */}
        {result && (
          <>

            <section className="results-heading">

              <div>
                <p className="eyebrow">ANALYSIS RESULTS</p>
                <h2>Route comparison</h2>
              </div>

              <span className="results-count">
                {routes.length} routes analyzed
              </span>

            </section>

            {/* RECOMMENDATION */}
            {recommendation && (
              <section className="recommendation-card">

                <div className="recommendation-icon">
                  <ShieldCheck size={25} />
                </div>

                <div className="recommendation-copy">
                  <span>RECOMMENDED ROUTE</span>
                  <h3>Route {recommendation.route_id}</h3>

                  <p>
                    {result.recommendation?.message ||
                      "Best route based on weather risk and travel time."}
                  </p>
                </div>

                <div className="recommendation-stats">
                  <strong>
                    {recommendation.distance_km?.toFixed(1)} km
                  </strong>
                  <span>Distance</span>
                </div>

                <div className="recommendation-stats">
                  <strong>
                    {recommendation.duration_minutes?.toFixed(0)} min
                  </strong>
                  <span>Travel time</span>
                </div>

              </section>
            )}

            {/* ROUTE CARDS */}
            <section className="route-grid">

              {routes.map((route, index) => {

                const analysis = route.analysis || route;

                const isSelected =
                  selectedRoute === route.route_id;

                const isRecommended =
                  recommendation?.route_id === route.route_id;

                return (
                  <button
                    type="button"
                    className={`route-card ${
                      isSelected ? "selected" : ""
                    }`}
                    key={route.route_id}
                    onClick={() => setSelectedRoute(route.route_id)}
                  >

                    <div className="route-card-top">

                      <span
                        className="route-number"
                        style={{ background: routeColors[index] }}
                      >
                        {route.route_id}
                      </span>

                      <span className="route-name">
                        ROUTE OPTION {route.route_id}
                      </span>

                      {isRecommended && (
                        <span className="best-tag">BEST</span>
                      )}

                    </div>

                    <div className="route-main-stat">
                      <strong>
                        {analysis.distance_km?.toFixed(1)} km
                      </strong>

                      <span>
                        {analysis.duration_minutes?.toFixed(0)} min
                      </span>
                    </div>

                    <div className="route-metrics">
                      <span>
                        Severe{" "}
                        <b>
                          {analysis.severe_miles?.toFixed(1) || 0} mi
                        </b>
                      </span>

                      <span>
                        High{" "}
                        <b>
                          {analysis.high_miles?.toFixed(1) || 0} mi
                        </b>
                      </span>
                    </div>

                    <div className="route-risk">

                      {analysis.has_no_travel ? (
                        <RiskBadge risk="NO_TRAVEL" />
                      ) : analysis.severe_miles > 0 ? (
                        <RiskBadge risk="SEVERE" />
                      ) : analysis.high_miles > 0 ? (
                        <RiskBadge risk="HIGH" />
                      ) : (
                        <RiskBadge risk="LOW" />
                      )}

                      <span>
                        {isSelected ? "Selected" : "View route"}
                      </span>

                    </div>

                  </button>
                );
              })}

            </section>

            {/* ROUTE MAP */}
            <section className="map-section">

              <div className="map-heading">

                <div>
                  <h3>Route map & weather checkpoints</h3>

                  <p>
                    {form.origin}
                    <ArrowRight size={13} />
                    {form.destination}
                  </p>
                </div>

                <div className="map-legend">
                  <span>
                    <i style={{ background: "#16a34a" }} />
                    Low
                  </span>

                  <span>
                    <i style={{ background: "#eab308" }} />
                    Moderate
                  </span>

                  <span>
                    <i style={{ background: "#f97316" }} />
                    High
                  </span>

                  <span>
                    <i style={{ background: "#dc2626" }} />
                    Severe
                  </span>

                  <span>
                    <i style={{ background: "#7f1d1d" }} />
                    No Travel
                  </span>
                </div>

              </div>

              <div className="map-container">

                <MapContainer
                  center={[27.3, 77.85]}
                  zoom={9}
                  scrollWheelZoom
                  style={{
                    height: "100%",
                    width: "100%",
                  }}
                >

                  <TileLayer
                    attribution='&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
                    url="https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png"
                  />

                 <FitRoutes routes={routes} />

{/* WEATHER RISK HEATMAP CORRIDOR */}
{activeCheckpoints.slice(0, -1).map((point, index) => {
  const nextPoint = activeCheckpoints[index + 1];

  const currentForecast = getForecastAtHour(
    point,
    forecastHour
  );

  const nextForecast = getForecastAtHour(
    nextPoint,
    forecastHour
  );

  const currentRisk = currentForecast
    ? getForecastRisk(
        currentForecast,
        Number(form.load_weight_lb)
      )
    : point.risk?.overall_risk || "LOW";

  const nextRisk = nextForecast
    ? getForecastRisk(
        nextForecast,
        Number(form.load_weight_lb)
      )
    : nextPoint.risk?.overall_risk || "LOW";

  const segmentRisk =
    RISK_LEVELS.indexOf(currentRisk) >=
    RISK_LEVELS.indexOf(nextRisk)
      ? currentRisk
      : nextRisk;

  return (
    <Polyline
      key={`heatmap-${point.checkpoint_number}`}
      positions={[
        [point.latitude, point.longitude],
        [nextPoint.latitude, nextPoint.longitude],
      ]}
      pathOptions={{
        color: riskColor(segmentRisk),
        weight: 16,
        opacity: 0.42,
        lineCap: "round",
        lineJoin: "round",
      }}
    />
  );
})}

{/* Alternative routes */}
{routes.map((route, index) => (
                    <Polyline
                      key={route.route_id}
                      positions={(route.geometry || []).map(
                        ([lng, lat]) => [lat, lng]
                      )}
                      pathOptions={{
                        color: routeColors[index],
                        weight:
                          route.route_id === selectedRoute ? 6 : 3,
                        opacity:
                          route.route_id === selectedRoute ? 0.95 : 0.4,
                      }}
                    />
                  ))}

                  {/* Weather checkpoints with slider-dependent risk */}
                  {activeCheckpoints.map((point) => {

                    const forecast = getForecastAtHour(
                      point,
                      forecastHour
                    );

                    const checkpointRisk = forecast
                      ? getForecastRisk(
                          forecast,
                          Number(form.load_weight_lb)
                        )
                      : point.risk?.overall_risk || "LOW";

                    return (
                      <CircleMarker
                        key={point.checkpoint_number}
                        center={[
                          point.latitude,
                          point.longitude,
                        ]}
                        radius={9}
                        pathOptions={{
                          color: riskColor(checkpointRisk),
                          fillColor: riskColor(checkpointRisk),
                          fillOpacity: 0.9,
                          weight: 2,
                        }}
                      >

                        <Popup>

                          <strong>
                            Checkpoint {point.checkpoint_number}
                          </strong>

                          <br />

                          Distance:{" "}
                          {point.distance_from_start_miles?.toFixed(1)}
                          {" "}miles

                          <br />

                          Forecast hour: {forecastHour}

                          <br />

                          Risk: {checkpointRisk}

                          <br />

                          Wind:{" "}
                          {forecast
                            ? (
                                forecast.wind_speed_kmh * 0.621371
                              ).toFixed(1)
                            : point.weather_in_assessment_units?.wind_mph?.toFixed(1)}
                          {" "}mph

                          <br />

                          Temperature:{" "}
                          {forecast?.temperature_c ??
                            point.weather?.temperature_c}
                          °C

                          <br />

                          Arrival: {point.estimated_arrival_time}

                        </Popup>

                      </CircleMarker>
                    );
                  })}

                </MapContainer>

              </div>

            </section>

            {/* 48-HOUR WEATHER HEATMAP SLIDER */}
            <section className="checkpoint-section heatmap-panel">

              <div className="map-heading">

                <div>
                  <h3>
                    <CloudSun
                      size={19}
                      style={{
                        display: "inline",
                        verticalAlign: "middle",
                        marginRight: 7,
                      }}
                    />
                    48-hour weather heatmap
                  </h3>

                  <p>
                    Explore changing forecast conditions along your selected route.
                  </p>
                </div>

                <span className="results-count">
                  +{forecastHour} hours from departure
                </span>

              </div>

              <div className="forecast-control">

                <div className="forecast-labels">
                  <span>Departure · 0h</span>
                  <strong>Hour {forecastHour}</strong>
                  <span>48 hours</span>
                </div>

                <input
                  className="forecast-slider"
                  type="range"
                  min="0"
                  max="48"
                  step="1"
                  value={forecastHour}
                  onChange={(event) =>
                    setForecastHour(Number(event.target.value))
                  }
                />

                <div className="forecast-legend">

                  <span>
                    <i style={{ background: "#16a34a" }} />
                    Low
                  </span>

                  <span>
                    <i style={{ background: "#eab308" }} />
                    Moderate
                  </span>

                  <span>
                    <i style={{ background: "#f97316" }} />
                    High
                  </span>

                  <span>
                    <i style={{ background: "#dc2626" }} />
                    Severe
                  </span>

                  <span>
                    <i style={{ background: "#7f1d1d" }} />
                    No Travel
                  </span>

                </div>

                <p className="forecast-note">
                  Checkpoint markers show the nearest available hourly
                  forecast for the selected hour. If hourly forecast data
                  is unavailable, the original arrival-time risk is shown.
                </p>

              </div>

            </section>

            {/* CHECKPOINT WEATHER TABLE */}
            <section className="checkpoint-section">

              <div className="map-heading">

                <div>
                  <h3>Checkpoint weather details</h3>

                  <p>
                    Route {activeRoute?.route_id} ·
                    Forecast at estimated arrival time
                  </p>
                </div>

              </div>

              <div className="table-scroll">

                <table>

                  <thead>
                    <tr>
                      <th>Checkpoint</th>
                      <th>Distance</th>
                      <th>Arrival time</th>
                      <th>Temperature</th>
                      <th>Wind</th>
                      <th>Rain</th>
                      <th>Snow</th>
                      <th>Risk</th>
                    </tr>
                  </thead>

                  <tbody>

                    {activeCheckpoints.map((point) => {

                      const forecast = getForecastAtHour(
                        point,
                        forecastHour
                      );

                      const currentRisk = forecast
                        ? getForecastRisk(
                            forecast,
                            Number(form.load_weight_lb)
                          )
                        : point.risk?.overall_risk || "LOW";

                      return (
                        <tr key={point.checkpoint_number}>

                          <td>#{point.checkpoint_number}</td>

                          <td>
                            {point.distance_from_start_miles?.toFixed(1)}
                            {" "}mi
                          </td>

                          <td>
                            {formatTime(point.estimated_arrival_time)}
                          </td>

                          <td>
                            {point.weather?.temperature_c?.toFixed(1)}°C
                          </td>

                          <td>
                            {point.weather_in_assessment_units?.wind_mph?.toFixed(1)}
                            {" "}mph
                          </td>

                          <td>
                            {point.weather_in_assessment_units?.rain_inches_per_hour?.toFixed(2)}
                            {" "}in/hr
                          </td>

                          <td>
                            {point.weather_in_assessment_units?.snow_inches_per_hour?.toFixed(2)}
                            {" "}in/hr
                          </td>

                          <td>
                            <RiskBadge risk={currentRisk} />
                          </td>

                        </tr>
                      );
                    })}

                  </tbody>

                </table>

              </div>

            </section>

          </>
        )}

      </main>

    </div>
  );
}

export default App;
