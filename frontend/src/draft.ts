import { z } from "zod";
import { categories, type Category, type Draft } from "@/domain";
const identifier = /^[a-z][a-z0-9]*(_[a-z0-9]+)*$/;
const placeholder = /\{\{([a-z][a-z0-9]*(?:_[a-z0-9]+)*)\}\}/g;

export function variables(body: string) {
  return [
    ...new Set(Array.from(body.matchAll(placeholder), (match) => match[1]!)),
  ];
}
export function renderMessage(body: string, samples: Map<string, string>) {
  return body.replace(placeholder, (token: string, name: string) =>
    samples.get(name)?.trim() ? samples.get(name)! : token,
  );
}
export const draftSchema = z.object({
  name: z
    .string()
    .max(64)
    .regex(
      identifier,
      "Use lowercase letters, numbers and single underscores. Start with a letter.",
    ),
  category: z.enum(Object.keys(categories) as Category[]),
  language: z.string().regex(/^[a-z]{2}$/, "Select a language."),
  body: z
    .string()
    .refine((body) => Boolean(body.trim()), "Enter a message.")
    .refine(
      (body) => Array.from(body).length <= 4096,
      "Use 4,096 characters or fewer.",
    )
    .refine(
      (body) =>
        !/[{}]/.test(body.replace(placeholder, "")) &&
        variables(body).every((name) => name.length <= 64),
      "Use {{snake_case}} variables with names up to 64 characters.",
    ),
}) satisfies z.ZodType<Draft>;
