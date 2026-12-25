import { render, screen, within, waitFor } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { createMemoryRouter, RouterProvider } from "react-router";
import { describe, it, expect, vi } from "vitest";
import type { Template } from "@/domain";
import { toast } from "sonner";
import { routes } from "@/routes";

const template: Template = {
  id: "5520cecf-0b05-4137-9942-16f69257f315",
  name: "delivery_update",
  category: "UTILITY",
  status: "DRAFT",
  language: "en",
  body: "Hi {{name}}!",
  variables: ["name"],
  version: 3,
  created_at: "2026-01-01T12:00:00Z",
  updated_at: "2026-01-01T13:00:00Z",
};
const page = { items: [template], total: 1, page: 1, page_size: 10 };
function mount(
  route: string,
  respond: (request: Request) => Response | Promise<Response>,
) {
  const user = userEvent.setup();
  const fetcher = vi.fn(async (request: Request) => respond(request));
  vi.stubGlobal("fetch", fetcher);
  const cache = new QueryClient({
    defaultOptions: { queries: { retry: false }, mutations: { retry: false } },
  });
  const router = createMemoryRouter(routes, { initialEntries: [route] });
  render(
    <QueryClientProvider client={cache}>
      <RouterProvider router={router} />
    </QueryClientProvider>,
  );
  return { user, fetcher };
}
describe("template management", () => {
  it("displays the list and sends combined filters", async () => {
    const { user, fetcher } = mount("/", () => Response.json(page));
    expect(
      await screen.findByRole("link", { name: template.name }),
    ).toBeVisible();
    await user.type(screen.getByRole("searchbox"), "ship");
    await user.selectOptions(screen.getByLabelText("Category"), "UTILITY");
    await user.selectOptions(screen.getByLabelText("Status"), "DRAFT");
    await user.selectOptions(screen.getByLabelText("Language"), "en");
    await waitFor(() => {
      const latest = fetcher.mock.lastCall![0];
      expect(
        Object.fromEntries(new URL(latest.url).searchParams),
      ).toMatchObject({
        q: "ship",
        category: "UTILITY",
        status: "DRAFT",
        language: "en",
        page: "1",
      });
    });
  });
  it("shows a loader then allows recovery after a failed request", async () => {
    let attempts = 0;
    const { user } = mount("/", () => {
      if (++attempts === 1) throw new Error("Offline");
      return Response.json(page);
    });
    expect(
      screen.getByRole("status", { name: "Loading templates" }),
    ).toBeVisible();
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Could not reach",
    );
    await user.click(screen.getByRole("button", { name: "Retry" }));
    expect(
      await screen.findByRole("link", { name: template.name }),
    ).toBeVisible();
  });
  it("validates fields and previews every occurrence from one sample", async () => {
    const { user, fetcher } = mount("/templates/new", () =>
      Response.json(template),
    );
    await user.click(await screen.findByRole("button", { name: "Save draft" }));
    expect(await screen.findByText("Enter a message.")).toBeVisible();
    expect(
      screen.getByText(/Use lowercase letters, numbers and single/),
    ).toBeVisible();
    await user.paste("bad name");
    await user.click(screen.getByLabelText("Message body"));
    await user.paste("Hi {{first_name}}, welcome back {{first_name}}!");
    await user.type(await screen.findByLabelText("first_name"), "Ada");
    expect(
      screen.getByRole("region", { name: "Message preview" }),
    ).toHaveTextContent("Hi Ada, welcome back Ada!");
    await user.click(screen.getByRole("link", { name: "Templates" }));
    const dialog = await screen.findByRole("alertdialog");
    await user.click(within(dialog).getByRole("button", { name: "Cancel" }));
    expect(screen.getByLabelText("Message body")).toHaveValue(
      "Hi {{first_name}}, welcome back {{first_name}}!",
    );
    expect(fetcher).not.toHaveBeenCalled();
  });
  it("confirms before deleting and uses the displayed version", async () => {
    const { user, fetcher } = mount("/", (request) =>
      request.method === "DELETE"
        ? new Response(null, { status: 204 })
        : Response.json(page),
    );
    await user.click(
      await screen.findByRole("button", {
        name: "Actions for " + template.name,
      }),
    );
    await user.click(
      await screen.findByRole("menuitem", { name: "Delete draft" }),
    );
    const dialog = await screen.findByRole("alertdialog");
    expect(fetcher).toHaveBeenCalledTimes(1);
    await user.click(
      within(dialog).getByRole("button", { name: "Delete draft" }),
    );
    await waitFor(() =>
      expect(fetcher.mock.calls.map(([request]) => request.method)).toContain(
        "DELETE",
      ),
    );
    expect(fetcher.mock.calls[1]![0].url).toContain(template.id + "?version=3");
  });
  it("keeps unsaved changes on conflict until explicit reload", async () => {
    let current = template;
    let payload: unknown;
    const { user } = mount("/templates/" + template.id, async (request) => {
      if (request.method === "PATCH") {
        payload = await request.json();
        current = {
          ...template,
          version: 4,
          body: "Changed elsewhere {{name}}",
        };
        return Response.json(
          { error: { code: "version_conflict", message: "Stale" } },
          { status: 409 },
        );
      }
      return Response.json(current);
    });
    const body = await screen.findByLabelText("Message body");
    await user.clear(body);
    await user.type(body, "My changes");
    await user.click(screen.getByRole("button", { name: "Save draft" }));
    const reload = await screen.findByRole("button", { name: "Reload latest" });
    expect(payload).toMatchObject({ body: "My changes", version: 3 });
    expect(body).toHaveValue("My changes");
    await user.click(reload);
    expect(
      await screen.findByDisplayValue("Changed elsewhere {{name}}"),
    ).toBeVisible();
  });
  it("keeps a newly saved draft addressable when submission fails", async () => {
    const { user } = mount("/templates/new", (request) => {
      if (request.url.endsWith("/submit"))
        return Response.json(
          {
            error: {
              code: "version_conflict",
              message: "Changed during submission",
            },
          },
          { status: 409 },
        );
      return Response.json(template);
    });
    await user.type(
      await screen.findByRole("textbox", { name: /Template name/ }),
      template.name,
    );
    await user.click(screen.getByLabelText("Message body"));
    await user.paste(template.body);
    await user.click(screen.getByRole("button", { name: "Submit for review" }));
    await user.click(
      within(await screen.findByRole("alertdialog")).getByRole("button", {
        name: "Submit for review",
      }),
    );
    expect(
      await screen.findByRole("heading", { name: template.name }),
    ).toBeVisible();
    expect(
      await screen.findByText(/Draft saved. Check submission status/),
    ).toBeVisible();
  });
});

describe("review regressions", () => {
  it("retries activity without saving pending edits", async () => {
    let attempts = 0;
    const { user, fetcher } = mount("/templates/" + template.id, (request) => {
      if (request.url.endsWith("/activity")) {
        if (++attempts === 1) throw new Error("Offline");
        return Response.json([]);
      }
      return Response.json(template);
    });
    const body = await screen.findByLabelText("Message body");
    await user.clear(body);
    await user.type(body, "Unsaved message");
    await user.click(screen.getByRole("button", { name: "Activity" }));
    await user.click(await screen.findByRole("button", { name: "Retry" }));
    await screen.findByRole("heading", { name: "Activity history" });
    await user.click(screen.getByRole("button", { name: "Content" }));
    expect(fetcher.mock.calls.map(([request]) => request.method)).toEqual([
      "GET",
      "GET",
      "GET",
    ]);
    expect(screen.getByLabelText("Message body")).toHaveValue(
      "Unsaved message",
    );
    expect(screen.getByRole("button", { name: "Save draft" })).toBeEnabled();
  });

  it("previews the visible body when a newer version has the same placeholders", async () => {
    let current = template;
    const { user, fetcher } = mount("/templates/" + template.id, (request) => {
      if (request.url.endsWith("/preview")) {
        current = { ...template, body: "Goodbye {{name}}!", version: 4 };
        return Response.json({ rendered: "Goodbye Ada!" });
      }
      return Response.json(current);
    });
    const name = await screen.findByRole("textbox", { name: /Template name/ });
    await user.type(name, "_edited");
    await user.click(screen.getByLabelText("name"));
    await user.paste("Ada");
    await waitFor(() => expect(fetcher).toHaveBeenCalledTimes(2));
    await user.tab();
    expect(
      screen.getByRole("region", { name: "Message preview" }),
    ).toHaveTextContent("Hi Ada!");
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "saved preview differs",
    );
    expect(name).toHaveValue(template.name + "_edited");
    expect(screen.getByLabelText("Message body")).toHaveValue(template.body);
    await user.click(screen.getByRole("button", { name: "Reload latest" }));
    expect(await screen.findByDisplayValue(current.body)).toBeVisible();
    expect(fetcher.mock.calls.map(([request]) => request.method)).toEqual([
      "GET",
      "POST",
      "GET",
    ]);
  });

  it("treats an empty 503 response as a failed deletion", async () => {
    const success = vi.spyOn(toast, "success");
    const { user } = mount("/", (request) =>
      request.method === "DELETE"
        ? new Response(null, {
            status: 503,
            headers: { "Content-Length": "0" },
          })
        : Response.json(page),
    );
    await user.click(
      await screen.findByRole("button", {
        name: "Actions for " + template.name,
      }),
    );
    await user.click(
      await screen.findByRole("menuitem", { name: "Delete draft" }),
    );
    await user.click(
      within(await screen.findByRole("alertdialog")).getByRole("button", {
        name: "Delete draft",
      }),
    );
    expect(await screen.findByRole("alert")).toHaveTextContent(
      "Unexpected response",
    );
    expect(success).not.toHaveBeenCalled();
    expect(screen.getByRole("link", { name: template.name })).toBeVisible();
  });
});
