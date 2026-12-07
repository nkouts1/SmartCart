import { expect, test } from "@playwright/test";
import fs from "node:fs/promises";
import path from "node:path";

test("catalog shows actual API products and keeps demo data explicit", async ({
  page,
  request,
}, testInfo) => {
  const response = await request.get(
    "http://127.0.0.1:18000/api/v1/products?page_size=12",
  );
  expect(response.ok()).toBeTruthy();
  const catalog = await response.json();
  expect(catalog.total).toBe(100);
  await page.goto("/");
  await expect(page.getByRole("heading", { level: 1 })).toBeVisible();
  for (const product of catalog.items.slice(0, 3)) {
    await expect(
      page.locator(`a[href="/products/${product.id}"]`).first(),
    ).toBeVisible();
  }
  await expect(page.locator("body")).toContainText(/συνθετικ/i);
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  expect(overflow).toBe(false);
  const qa = path.resolve(__dirname, "../../.local/qa");
  await fs.mkdir(qa, { recursive: true });
  await page.screenshot({
    path: path.join(qa, `catalog-${testInfo.project.name}.png`),
    fullPage: true,
  });
});

test("search, category and pagination preserve real results", async ({
  page,
  request,
}) => {
  const initial = await (
    await request.get("http://127.0.0.1:18000/api/v1/products?page_size=12")
  ).json();
  const product = initial.items[0];
  await page.goto("/");
  await page.locator('input[name="q"]').fill(product.name);
  await page
    .locator("form")
    .first()
    .getByRole("button", { name: /αναζήτηση/i })
    .click();
  await expect(page).toHaveURL(/q=/);
  await expect(
    page.locator(`a[href="/products/${product.id}"]`).first(),
  ).toBeVisible();
  await expect(page.locator('input[name="q"]')).toHaveValue(product.name);

  await page.goto("/");
  await page.locator('select[name="category"]').selectOption(product.category);
  await page
    .locator("form")
    .first()
    .getByRole("button", { name: /αναζήτηση/i })
    .click();
  await expect(page).toHaveURL(/category=/);
  await expect(page.locator('select[name="category"]')).toHaveValue(
    product.category,
  );
  await expect(
    page.locator(`a[href="/products/${product.id}"]`).first(),
  ).toBeVisible();

  await page.goto("/");
  await page.getByRole("link", { name: /επόμενη/i }).click();
  await expect(page).toHaveURL(/page=2/);
  const second = await (
    await request.get(
      "http://127.0.0.1:18000/api/v1/products?page=2&page_size=12",
    )
  ).json();
  await expect(
    page.locator(`a[href="/products/${second.items[0].id}"]`).first(),
  ).toBeVisible();
});

test("detail compares offers and empty searches stay honest", async ({
  page,
  request,
}) => {
  const catalog = await (
    await request.get("http://127.0.0.1:18000/api/v1/products?page_size=1")
  ).json();
  const product = catalog.items[0];
  await page.goto(`/products/${product.id}`);
  await expect(page.getByRole("heading", { level: 1 })).toHaveText(
    product.name,
  );
  for (const offer of product.offers) {
    await expect(
      page.getByText(offer.retailer_name, { exact: true }).first(),
    ).toBeVisible();
  }
  const overflow = await page.evaluate(
    () => document.documentElement.scrollWidth > window.innerWidth,
  );
  expect(overflow).toBe(false);
  await page.goto("/?q=zzzz-no-such-product-456");
  await expect(page.locator('a[href^="/products/"]')).toHaveCount(0);
  await expect(page.locator("body")).toContainText(/δεν βρέθηκαν/i);
});
