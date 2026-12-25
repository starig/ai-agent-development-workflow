import { Shell } from "./components/Shell";
import { Dashboard } from "./Dashboard";

async function editor() {
  return { Component: (await import("./Editor")).EditorPage };
}
export const routes = [
  {
    path: "/",
    element: <Shell />,
    children: [
      { index: true, element: <Dashboard /> },
      { path: "templates/new", lazy: editor },
      { path: "templates/:templateId", lazy: editor },
    ],
  },
];
