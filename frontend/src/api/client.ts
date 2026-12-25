import createClient from "openapi-fetch";
import type { components, paths } from "./generated";
import type { Draft, Template } from "@/domain";

const client = createClient<paths>({
  baseUrl: window.location.origin,
  fetch: (request) => fetch(request, { signal: AbortSignal.timeout(15000) }),
});
const collection = "/api/v1/templates";
const resource = "/api/v1/templates/{template_id}";
export type Filters = NonNullable<
  paths[typeof collection]["get"]["parameters"]["query"]
>;
export type Action =
  "submit" | "archive" | "revise" | "demo/approve" | "demo/reject";

export class ApiError extends Error {
  constructor(
    public code: string,
    message: string,
  ) {
    super(message);
  }
}
async function unwrap<Result>(
  promise: Promise<{
    response: Response;
    data?: Result;
    error?: components["schemas"]["ErrorResponse"];
  }>,
) {
  const { data, error, response } = await promise.catch((cause: unknown) => {
    throw new Error(
      "Could not reach MessageKit. Check the server connection.",
      { cause },
    );
  });
  if (!response.ok || error)
    throw new ApiError(
      error?.error?.code ?? "unknown",
      error?.error?.message ?? "Unexpected response from MessageKit.",
    );
  return data as Result;
}
function path(template_id: string) {
  return { path: { template_id } };
}
export const api = {
  list: (query: Filters) =>
    unwrap(client.GET(collection, { params: { query } })),
  read: (templateId: string) =>
    unwrap(client.GET(resource, { params: path(templateId) })),
  activity: (templateId: string) =>
    unwrap(client.GET(`${resource}/activity`, { params: path(templateId) })),
  preview: (templateId: string, values: Record<string, string>) =>
    unwrap(
      client.POST(`${resource}/preview`, {
        params: path(templateId),
        body: { values },
      }),
    ),
  save: (body: Draft, original?: Template) =>
    original
      ? unwrap(
          client.PATCH(resource, {
            params: path(original.id),
            body: { ...body, version: original.version },
          }),
        )
      : unwrap(client.POST(collection, { body })),
  change: (template: Template, action: Action) =>
    unwrap(
      client.POST(`${resource}/${action}`, {
        params: path(template.id),
        body: { version: template.version },
      }),
    ),
  remove: (template: Template) =>
    unwrap(
      client.DELETE(resource, {
        params: { ...path(template.id), query: { version: template.version } },
      }),
    ),
};
