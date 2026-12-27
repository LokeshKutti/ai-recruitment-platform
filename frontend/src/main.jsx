import "bootstrap/dist/css/bootstrap.min.css";
import "bootstrap-icons/font/bootstrap-icons.css";
import "@fontsource/jost/400.css";
import "@fontsource/jost/500.css";
import "@fontsource/jost/600.css";
import "@fontsource/alfa-slab-one/400.css";
import "@fontsource/oleo-script/700.css";
import { createRoot } from "react-dom/client";
import { BrowserRouter, Navigate, Route, Routes } from "react-router-dom";

import { getToken } from "./api";
import { currentTheme, ThemeToggle } from "./ui";
import Layout from "./Layout";
import Assistant from "./pages/Assistant";
import CandidateDetail from "./pages/CandidateDetail";
import Candidates from "./pages/Candidates";
import Dashboard from "./pages/Dashboard";
import Interview from "./pages/Interview";
import Interviews from "./pages/Interviews";
import JobDetail from "./pages/JobDetail";
import Jobs from "./pages/Jobs";
import Login from "./pages/Login";
import "./theme.css";

// Set before the first paint so the page does not flash the wrong colours.
document.documentElement.dataset.bsTheme = currentTheme();

function HrOnly({ children }) {
  return getToken() ? children : <Navigate to="/login" replace />;
}

createRoot(document.getElementById("root")).render(
  <BrowserRouter>
    <ThemeToggle />
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/interview/:token" element={<Interview />} />
      <Route element={<HrOnly><Layout /></HrOnly>}>
        <Route path="/" element={<Dashboard />} />
        <Route path="/assistant" element={<Assistant />} />
        <Route path="/jobs" element={<Jobs />} />
        <Route path="/jobs/:id" element={<JobDetail />} />
        <Route path="/candidates" element={<Candidates />} />
        <Route path="/candidates/:id" element={<CandidateDetail />} />
        <Route path="/interviews" element={<Interviews />} />
      </Route>
      <Route path="*" element={<Navigate to="/" replace />} />
    </Routes>
  </BrowserRouter>
);
