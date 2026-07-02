import { BrowserRouter, Routes, Route } from "react-router-dom";

import MainLayout from "../layouts/MainLayout";

import Dashboard from "../pages/Dashboard";
import Employees from "../pages/Employees";
import Attendance from "../pages/Attendance";
import GatePass from "../pages/GatePass";
import Payroll from "../pages/Payroll";
import Contractors from "../pages/Contractors";
import Compliance from "../pages/Compliance";
import Reports from "../pages/Reports";
import ExitManagement from "../pages/ExitManagement";

function AppRoutes() {
  return (
    <BrowserRouter>
      <MainLayout>
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/employees" element={<Employees />} />
          <Route path="/attendance" element={<Attendance />} />
          <Route path="/gatepass" element={<GatePass />} />
          <Route path="/payroll" element={<Payroll />} />
          <Route path="/contractors" element={<Contractors />} />
          <Route path="/compliance" element={<Compliance />} />
          <Route path="/reports" element={<Reports />} />
          <Route path="/exit" element={<ExitManagement />} />
        </Routes>
      </MainLayout>
    </BrowserRouter>
  );
}

export default AppRoutes;