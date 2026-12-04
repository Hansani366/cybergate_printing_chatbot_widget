import { Outlet, Route, Routes } from "react-router";

import AdminShell from "@/components/AdminShell";
import LoginPage from "@/pages/admin/LoginPage";
import MaterialsPage from "@/pages/admin/MaterialsPage";
import OrderDetailPage from "@/pages/admin/OrderDetailPage";
import OrdersPage from "@/pages/admin/OrdersPage";
import StaffPage from "@/pages/admin/StaffPage";
import UsagePage from "@/pages/admin/UsagePage";
import EmbedPage from "@/pages/EmbedPage";
import NotFoundPage from "@/pages/NotFoundPage";
import OrderPage from "@/pages/OrderPage";

// "/" is the full order page and "/embed" is the chat inside the widget iframe.
// The admin pages share AdminShell. The API checks the login and the role on every request.
export default function App() {
  return (
    <Routes>
      <Route path="/" element={<OrderPage />} />
      <Route path="/embed" element={<EmbedPage />} />
      <Route path="/admin/login" element={<LoginPage />} />

      <Route
        path="/admin"
        element={
          <AdminShell>
            <Outlet />
          </AdminShell>
        }
      >
        <Route index element={<OrdersPage />} />
        <Route path="orders/:id" element={<OrderDetailPage />} />
        <Route path="materials" element={<MaterialsPage />} />
        <Route path="staff" element={<StaffPage />} />
        <Route path="usage" element={<UsagePage />} />
      </Route>

      <Route path="*" element={<NotFoundPage />} />
    </Routes>
  );
}
