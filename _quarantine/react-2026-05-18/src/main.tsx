import React from "react";
import ReactDOM from "react-dom/client";
import { AppRouter } from "@/app/AppRouter";
import { AppProviders } from "@/app/providers";
import "./styles.css";

ReactDOM.createRoot(document.getElementById("root")!).render(
  <React.StrictMode>
    <AppProviders>
      <AppRouter />
    </AppProviders>
  </React.StrictMode>,
);
