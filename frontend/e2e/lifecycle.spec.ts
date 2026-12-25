import { test, expect } from "@playwright/test";
import { randomUUID } from "node:crypto";

test("create, preview, edit and submit a real draft with history", async ({
  page,
}) => {
  const name = "journey_" + randomUUID().replaceAll("-", "");
  await page.goto("/");
  await page.getByRole("link", { name: "Create template" }).click();
  await page.getByLabel("Template name", { exact: false }).fill(name);
  await page
    .getByLabel("Message body")
    .fill("Hello {{customer_name}}, order {{order_id}} is ready.");
  await page.getByLabel("customer_name", { exact: true }).fill("Alex");
  await page.getByLabel("order_id", { exact: true }).fill("48291");
  await expect(
    page.getByRole("region", { name: "Message preview" }),
  ).toContainText("Hello Alex, order 48291 is ready.");
  await page.getByRole("button", { name: "Save draft" }).click();
  await expect(page.getByRole("heading", { name })).toBeVisible();
  await page.getByRole("link", { name: "Templates", exact: true }).click();
  await page.getByRole("searchbox").fill(name);
  await page.getByRole("link", { name, exact: true }).click();
  await page
    .getByLabel("Message body")
    .fill("Hello {{customer_name}}, order {{order_id}} just shipped.");
  await page.getByRole("button", { name: "Save draft" }).click();
  await expect(page.getByRole("button", { name: "Save draft" })).toBeDisabled();
  await page.getByRole("button", { name: "Submit for review" }).click();
  await page
    .getByRole("alertdialog")
    .getByRole("button", { name: "Submit for review" })
    .click();
  await expect(page.locator("header")).toContainText("In review");
  await page.getByRole("button", { name: "Activity" }).click();
  const history = page.getByRole("list", { name: "Activity history" });
  await expect(history.getByRole("listitem")).toHaveCount(3);
  await expect(history).toContainText("Submitted for review");
  await expect(history).toContainText("Draft updated");
  await expect(history).toContainText("Draft created");
  await page.getByRole("button", { name: "Content" }).click();
  for (const action of ["Demo reject", "Revise"]) {
    await page.getByRole("button", { name: action }).click();
    await page
      .getByRole("alertdialog")
      .getByRole("button", { name: action })
      .click();
  }
  await expect(page.getByLabel("Message body")).toBeEditable();
  await page.getByRole("link", { name: "Templates", exact: true }).click();
  await page.getByRole("searchbox").fill(name);
  await page.getByRole("button", { name: "Actions for " + name }).click();
  await page.getByRole("menuitem", { name: "Delete draft" }).click();
  await page
    .getByRole("alertdialog")
    .getByRole("button", { name: "Delete draft" })
    .click();
  await expect(
    page.getByRole("heading", { name: "No templates found" }),
  ).toBeVisible();
});
