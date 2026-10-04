import { RouterProvider } from "@tanstack/react-router";
import { createRoot } from "react-dom/client";

import { getRouter } from "./components/router";
import "./components/styles.css";
import "leaflet/dist/leaflet.css";

const rootElement = document.getElementById("root");

if (!rootElement) {
  throw new Error('Missing React mount element: "root".');
}

createRoot(rootElement).render(<RouterProvider router={getRouter()} />);