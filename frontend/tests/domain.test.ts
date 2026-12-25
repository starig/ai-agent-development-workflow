import { describe, it, expect } from "vitest";
import { variables, draftSchema, renderMessage } from "@/draft";

describe("placeholder grammar", () => {
  it("keeps distinct variables in order and inserts values literally", () => {
    const body = "Hi {{name}}, {{order_id}} for {{name}}";
    expect(variables(body)).toEqual(["name", "order_id"]);
    expect(
      renderMessage(
        body,
        new Map([
          ["name", "{{order_id}}"],
          ["order_id", "$1"],
        ]),
      ),
    ).toBe("Hi {{order_id}}, $1 for {{order_id}}");
  });
  it.each([
    " ",
    "{{ bad }}",
    "{broken}",
    "{{{name}}}",
    "{{customer__name}}",
    "{{Name}}",
    "{{" + "a".repeat(65) + "}}",
  ])("rejects malformed body %s", (body) => {
    expect(
      draftSchema.safeParse({
        name: "order_update",
        body,
        category: "UTILITY",
        language: "en",
      }).success,
    ).toBe(false);
  });
});
