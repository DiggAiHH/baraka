import { createRootRoute, createRoute, createRouter } from "@tanstack/react-router";
import { CommandCenter } from "./CommandCenter";

const rootRoute = createRootRoute({
  component: CommandCenter,
});

const indexRoute = createRoute({
  getParentRoute: () => rootRoute,
  path: "/",
  component: CommandCenter,
});

export const router = createRouter({
  routeTree: rootRoute.addChildren([indexRoute]),
});

declare module "@tanstack/react-router" {
  interface Register {
    router: typeof router;
  }
}
