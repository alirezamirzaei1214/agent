import { Navigate, Route, Routes } from "react-router-dom";
import { useAuth } from "./auth/AuthContext.jsx";
import Layout from "./components/Layout.jsx";
import Appointments from "./pages/Appointments.jsx";
import Catalog from "./pages/Catalog.jsx";
import Conversations from "./pages/Conversations.jsx";
import Customers from "./pages/Customers.jsx";
import Knowledge from "./pages/Knowledge.jsx";
import Login from "./pages/Login.jsx";
import Payments from "./pages/Payments.jsx";
import Reports from "./pages/Reports.jsx";
import Settings from "./pages/Settings.jsx";
import Today from "./pages/Today.jsx";
import Advisor from "./pages/growth/Advisor.jsx";
import Capacity from "./pages/growth/Capacity.jsx";
import Efficiency from "./pages/growth/Efficiency.jsx";
import LeadConversion from "./pages/growth/LeadConversion.jsx";
import Performance from "./pages/growth/Performance.jsx";
import Profitability from "./pages/growth/Profitability.jsx";
import Retention from "./pages/growth/Retention.jsx";

function Private({ children }) {
  const { user } = useAuth();
  return user ? children : <Navigate to="/login" replace />;
}

export default function App() {
  const { user } = useAuth();
  return (
    <Routes>
      <Route path="/login" element={<Login />} />
      <Route path="/" element={user ? <Layout><Today /></Layout> : <Navigate to="/login" replace />} />
      <Route path="*" element={
        <Private>
          <Layout>
            <Routes>
              <Route path="/appointments" element={<Appointments />} />
              <Route path="/payments" element={<Payments />} />
              <Route path="/conversations" element={<Conversations />} />
              <Route path="/customers" element={<Customers />} />
              <Route path="/catalog" element={<Catalog />} />
              <Route path="/knowledge" element={<Knowledge />} />
              <Route path="/reports" element={<Reports />} />
              <Route path="/settings" element={<Settings />} />
              <Route path="/growth/performance" element={<Performance />} />
              <Route path="/growth/lead-conversion" element={<LeadConversion />} />
              <Route path="/growth/capacity" element={<Capacity />} />
              <Route path="/growth/retention" element={<Retention />} />
              <Route path="/growth/profitability" element={<Profitability />} />
              <Route path="/growth/efficiency" element={<Efficiency />} />
              <Route path="/growth/advisor" element={<Advisor />} />
            </Routes>
          </Layout>
        </Private>
      } />
    </Routes>
  );
}
