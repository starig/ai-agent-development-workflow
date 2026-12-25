import type { components } from "@/api/generated";

type Schemas = components["schemas"];
export type Template = Schemas["TemplateRead"];
export type Draft = Schemas["TemplateCreate"];
export type Activity = Schemas["ActivityRead"];
export type Category = Template["category"];
export type Status = Template["status"];
export const categories = {
  UTILITY: "Utility",
  MARKETING: "Marketing",
  AUTHENTICATION: "Authentication",
} satisfies Record<Category, string>;
export const statuses = {
  DRAFT: "Draft",
  IN_REVIEW: "In review",
  APPROVED: "Approved",
  REJECTED: "Rejected",
  ARCHIVED: "Archived",
} satisfies Record<Status, string>;
export const languages: Record<string, string> = {
  en: "English",
  es: "Spanish",
  fr: "French",
  de: "German",
  pt: "Portuguese",
  it: "Italian",
  nl: "Dutch",
  ja: "Japanese",
  zh: "Chinese",
  ar: "Arabic",
  hi: "Hindi",
  pl: "Polish",
};
export function relativeDate(timestamp: string) {
  const seconds = Math.max(0, (Date.now() - Date.parse(timestamp)) / 1000);
  if (seconds < 60) return "Just now";
  if (seconds < 3600) return Math.floor(seconds / 60) + " min ago";
  if (seconds < 86400) {
    const hours = Math.floor(seconds / 3600);
    return hours === 1 ? "1 hour ago" : hours + " hours ago";
  }
  if (seconds < 604800) {
    const days = Math.floor(seconds / 86400);
    return days === 1 ? "1 day ago" : days + " days ago";
  }
  return new Date(timestamp).toLocaleDateString("en", {
    month: "short",
    day: "numeric",
    year: "numeric",
  });
}
