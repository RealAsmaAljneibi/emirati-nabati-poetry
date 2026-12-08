import { createBrowserRouter, Navigate } from "react-router-dom";
import { Layout } from "./Layout";
import { Home } from "../pages/Home";

export const router = createBrowserRouter([
  {
    element: <Layout />,
    children: [
      { path: "/", element: <Home /> },
      { path: "*", element: <Navigate to="/" replace /> },
    ],
  },
]);
