#!/usr/bin/env node
import { lightpanda } from "@lightpanda/browser";
import puppeteer from "puppeteer-core";

const url = process.argv[2];

if (!url) {
  console.error("Usage: node lightpanda-scraper.mjs <url>");
  process.exit(1);
}

async function scrape() {
  const lpdopts = {
    host: "127.0.0.1",
    port: 9222,
  };
  const proc = await lightpanda.serve({
    ...lpdopts,
    headless: true,
  });

  try {
    const browser = await puppeteer.connect({
      browserWSEndpoint: `ws://${lpdopts.host}:${lpdopts.port}`,
    });
    const page = await browser.newPage();
    await page.goto(url, { waitUntil: "domcontentloaded", timeout: 30000 });
    const content = await page.content();
    console.log(content);
    await browser.close();
  } catch (error) {
    console.error(error);
    process.exitCode = 1;
  } finally {
    proc.stdout?.destroy();
    proc.stderr?.destroy();
    proc.kill();
  }
}

scrape();

