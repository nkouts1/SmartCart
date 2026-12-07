import { defineConfig, devices } from "@playwright/test";
import path from "node:path";

const backend = path.resolve(__dirname, "../backend");
const python =
  process.env.SMARTCART_PYTHON ??
  (process.platform === "win32"
    ? path.join(backend, ".venv/Scripts/python.exe")
    : "python");

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  workers: 1,
  retries: process.env.CI ? 1 : 0,
  reporter: "list",
  use: {
    baseURL: "http://127.0.0.1:3100",
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  projects: [
    { name: "desktop", use: { ...devices["Desktop Chrome"] } },
    {
      name: "mobile",
      use: { ...devices["iPhone 13"], defaultBrowserType: "chromium" },
    },
  ],
  webServer: [
    {
      command: `"${python}" -m uvicorn app.main:app --host 127.0.0.1 --port 18000`,
      cwd: backend,
      url: "http://127.0.0.1:18000/readyz",
      reuseExistingServer: false,
      timeout: 30_000,
    },
    {
      command:
        "node node_modules/next/dist/bin/next start --hostname 127.0.0.1 --port 3100",
      url: "http://127.0.0.1:3100",
      env: { API_URL: "http://127.0.0.1:18000", NEXT_TELEMETRY_DISABLED: "1" },
      reuseExistingServer: false,
      timeout: 30_000,
    },
  ],
});
