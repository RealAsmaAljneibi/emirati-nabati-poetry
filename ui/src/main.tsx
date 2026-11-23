import { StrictMode } from "react";
import { createRoot } from "react-dom/client";
import { RouterProvider } from "react-router-dom";
import { AppProvider } from "./app/AppContext";
import { router } from "./app/routes";
import { engineConfigured, httpAdapter } from "./engine/httpAdapter";
import { mockAdapter } from "./engine/mockAdapter";
import "./styles/index.css";

createRoot(document.getElementById("root")!).render(
  <StrictMode>
    <AppProvider engine={engineConfigured ? httpAdapter : mockAdapter}>
      <RouterProvider router={router} />
    </AppProvider>
  </StrictMode>,
);
