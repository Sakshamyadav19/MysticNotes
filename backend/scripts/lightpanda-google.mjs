'use strict';

import { spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import path from 'node:path';

const query = process.argv.slice(2).join(' ').trim();

if (!query) {
  console.error('Usage: node lightpanda-google.mjs "<search terms>"');
  process.exit(1);
}

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const scraperScript = path.resolve(__dirname, 'lightpanda-scraper.mjs');

async function fetchGoogleNewsRss(q) {
  const encoded = encodeURIComponent(q);
  const url = `https://news.google.com/rss/search?q=${encoded}&hl=en-US&gl=US&ceid=US:en`;
  const response = await fetch(url, {
    headers: {
      'User-Agent':
        'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0 Safari/537.36',
    },
  });
  if (!response.ok) {
    throw new Error(`Google responded with status ${response.status}`);
  }
  return await response.text();
}

function runLightpandaScraper(url, label) {
  const start = Date.now();
  console.error(`[Lightpanda] starting scrape (${label}): ${url}`);
  const result = spawnSync('node', [scraperScript, url], {
    encoding: 'utf-8',
    stdio: ['ignore', 'pipe', 'pipe'],
  });
  if (result.status !== 0) {
    throw new Error(result.stderr || `Lightpanda scraper failed for ${url}`);
  }
  const lines = result.stdout.split('\n').filter((line) => !line.includes("Lightpanda's CDP server"));
  const content = lines.join('\n');
  console.error(
    `[Lightpanda] completed (${label}) in ${Date.now() - start}ms – ${content.length} chars returned`,
  );
  return content;
}

function sanitizeResults(results) {
  const seen = new Set();
  return results.filter((item) => {
    if (!item.url || !item.title) return false;
    const key = item.url.split('#')[0];
    if (seen.has(key)) return false;
    seen.add(key);
    return true;
  });
}

function parseGoogleResults(xml) {
  const results = [];
  const itemRegex = /<item>([\s\S]*?)<\/item>/g;
  let match;
  while ((match = itemRegex.exec(xml))) {
    const block = match[1];
    const titleMatch = block.match(/<title>(<!\[CDATA\[)?([\s\S]*?)(\]\]>)?<\/title>/);
    const linkMatch = block.match(/<link>([\s\S]*?)<\/link>/);
    if (!titleMatch || !linkMatch) continue;
    const title = titleMatch[2].trim();
    let url = linkMatch[1].trim();
    if (url.includes('url=')) {
      url = decodeURIComponent(url.split('url=')[1].split('&')[0]);
    }
    if (url && title) {
      results.push({ title, url });
    }
  }
  return sanitizeResults(results).slice(0, 5);
}

function clipContent(html, limit = 20000) {
  return html.replace(/<script[\s\S]*?<\/script>/gi, '')
    .replace(/<style[\s\S]*?<\/style>/gi, '')
    .replace(/<[^>]+>/g, ' ')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, limit);
}

async function run() {
  try {
    const rss = await fetchGoogleNewsRss(query);
    const topResults = parseGoogleResults(rss);
    console.error(`[Lightpanda] fetched ${topResults.length} Google News results for query "${query}"`);

    const enriched = topResults.map((item, index) => {
      try {
        const pageHtml = runLightpandaScraper(item.url, `result-${index + 1}`);
        return {
          title: item.title,
          url: item.url,
          content: clipContent(pageHtml),
        };
      } catch (err) {
        return {
          title: item.title,
          url: item.url,
          content: '',
          error: err?.message ?? 'Failed to fetch',
        };
      }
    });

    console.log(JSON.stringify(enriched));
  } catch (error) {
    console.error(error);
    process.exitCode = 1;
  }
}

run();

