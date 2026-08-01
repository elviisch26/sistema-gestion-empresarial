/**
 * CI-only E2E test: full create-venta flow.
 *
 * Prerequisites:
 *   - Backend running at localhost:8000 (Docker Compose)
 *   - Frontend dev server running at localhost:5173
 *   - Admin credentials: admin@example.com / admin123
 *
 * Run: npx playwright test --project=chromium
 * CI:  npx playwright test
 */
import { test, expect } from "@playwright/test";

test.describe("Venta Creation Flow", () => {
  test("full create-venta flow — login → navigate to ventas → create sale with items → verify success", async ({
    page,
  }) => {
    // ── Step 1: Navigate to login page ────────────────────────────────
    await page.goto("/login");
    await expect(page.locator("h1")).toContainText("SGE");

    // ── Step 2: Login with admin credentials ──────────────────────────
    await page.fill("#email", "admin@example.com");
    await page.fill('input[type="password"]', "admin123");
    await page.click('button[type="submit"]');

    // Wait for dashboard to load (redirect from /login to /)
    await expect(page).toHaveURL("/", { timeout: 10_000 });

    // ── Step 3: Navigate to Ventas via sidebar ────────────────────────
    await page.click('a[href="/ventas"]');
    await expect(page.locator("h1")).toContainText("Ventas", { timeout: 10_000 });

    // ── Step 4: Click "Nueva venta" ───────────────────────────────────
    await page.click('text=+ Nueva venta');
    await expect(page.locator("h1")).toContainText("Nueva Venta", { timeout: 10_000 });

    // ── Step 5: Select a cliente (if available) ───────────────────────
    // The clientes page was seeded with test data; select first option
    const clienteSelect = page.locator("select").first();
    const clienteOptions = await clienteSelect.locator("option").all();
    if (clienteOptions.length > 1) {
      await clienteSelect.selectOption(clienteOptions[1].getAttribute("value")!);
    }

    // ── Step 6: Add a product line item ───────────────────────────────
    // The productos page was seeded — select first product
    const productSelects = page.locator("select");
    const firstProductSelect = productSelects.first();
    const productOptions = await firstProductSelect.locator("option").all();
    if (productOptions.length > 1) {
      await firstProductSelect.selectOption(productOptions[1].getAttribute("value")!);
    }

    // Set quantity
    const qtyInput = page.locator('input[type="number"]').first();
    await qtyInput.fill("2");

    // ── Step 7: Add a payment ─────────────────────────────────────────
    const metodoPagoSelect = page.locator("select").last();
    await metodoPagoSelect.selectOption("efectivo");

    const montoInput = page.locator('input[type="number"]').last();
    await montoInput.fill("5000");

    // ── Step 8: Submit the form ────────────────────────────────────────
    await page.click('button[type="submit"]');

    // ── Step 9: Verify success — redirected to ventas list ────────────
    await expect(page).toHaveURL("/ventas", { timeout: 15_000 });

    // Verify the ventas page loaded — should show a success toast or the list
    // (exact indicator depends on implementation; checking h1 for "Ventas")
    await expect(page.locator("h1")).toContainText("Ventas");
  });
});
