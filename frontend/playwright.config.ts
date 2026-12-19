import { defineConfig } from "@playwright/test";
export default defineConfig({
  testDir: "tests",
  testMatch: "*.spec.ts",
  workers: 1,
  timeout: 90000,
  expect: { timeout: 15000 },
  use: {
    baseURL: process.env.FRONTEND_TEST_URL || "http://127.0.0.1:3100",
    headless: true,
    launchOptions: {
      executablePath: process.env.CHROME_BIN || "/usr/bin/chromium",
      args: ["--enable-unsafe-swiftshader"],
    },
    trace: "retain-on-failure",
    screenshot: "only-on-failure",
  },
  reporter: "list",
});
