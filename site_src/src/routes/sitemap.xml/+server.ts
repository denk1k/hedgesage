import type { RequestHandler } from './$types';
import { readFileSync } from 'fs';
import { join } from 'path';

const ITEMS_PER_PAGE = 24;
const BASE_URL = 'https://denk1k.github.io/hedgesage';
const DATA_URL = 'https://raw.githubusercontent.com/denk1k/hedgesage/refs/heads/main/top_funds.json';

async function getFundsData(): Promise<any> {
    try {
        // Try local file first (during build time)
        try {
            // In SvelteKit build, process.cwd() is often the project root
            const pathsToTry = [
                join(process.cwd(), 'top_funds.json'),
                join(process.cwd(), '../top_funds.json'),
                join(process.cwd(), 'static/top_funds.json')
            ];

            for (const p of pathsToTry) {
                try {
                    const data = readFileSync(p, 'utf-8');
                    console.log(`Successfully read funds data from ${p}`);
                    return JSON.parse(data);
                } catch (e) {
                    // ignore
                }
            }
        } catch (fsError) {
            console.log('Local file read failed:', (fsError as Error).message);
        }

        // Fallback to fetch
        console.log('Attempting to fetch from URL:', DATA_URL);
        const response = await fetch(DATA_URL);
        if (!response.ok) {
            console.error('Failed to fetch funds data:', response.status, response.statusText);
            throw new Error('Failed to fetch funds data');
        }
        return await response.json();
    } catch (error) {
        console.error('Error getting funds data:', error);
        throw error;
    }
}

export const GET: RequestHandler = async () => {
    try {
        const fundsData = await getFundsData();
        // Count entries with backtest results
        const validFunds = Object.entries(fundsData).filter(([_, fund]: [string, any]) => fund.backtest_results);
        const fundsCount = validFunds.length;
        const totalPages = Math.ceil(fundsCount / ITEMS_PER_PAGE);
        const today = new Date().toISOString().split('T')[0];

        console.log(`Sitemap: Found ${fundsCount} funds with backtest results (out of ${Object.keys(fundsData).length} total), generating ${totalPages} pages`);

        const urls: string[] = [];

        // Add the first page without filters (default view)
        urls.push(`    <url>
        <loc>${BASE_URL}/</loc>
        <lastmod>${today}</lastmod>
        <changefreq>daily</changefreq>
        <priority>1.0</priority>
    </url>`);

        urls.push(`    <url>
        <loc>${BASE_URL}/walk-forward</loc>
        <lastmod>${today}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>0.9</priority>
    </url>`);

        // first page with filters=clear to show all funds
        urls.push(`    <url>
        <loc>${BASE_URL}/?filters=clear</loc>
        <lastmod>${today}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>0.8</priority>
    </url>`);

        // paginated pages with filters=clear
        for (let page = 2; page <= totalPages; page++) {
            urls.push(`    <url>
        <loc>${BASE_URL}/?page=${page}&amp;filters=clear</loc>
        <lastmod>${today}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>0.8</priority>
    </url>`);
        }

        // Add individual fund pages
        validFunds.forEach(([cik, fund]) => {
            urls.push(`    <url>
        <loc>${BASE_URL}/funds/${cik}</loc>
        <lastmod>${today}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>0.9</priority>
    </url>`);
        });

        const sitemap = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
${urls.join('\n')}
</urlset>`.trim();

        console.log(`Sitemap: Generated ${urls.length} URLs`);

        return new Response(sitemap, {
            headers: {
                'Content-Type': 'application/xml',
                'Cache-Control': 'max-age=0, s-maxage=3600'
            }
        });
    } catch (error) {
        console.error('Error generating sitemap:', error);
        // minimal sitemap with just the base URL
        const today = new Date().toISOString().split('T')[0];
        const fallbackSitemap = `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
    <url>
        <loc>${BASE_URL}/</loc>
        <lastmod>${today}</lastmod>
        <changefreq>weekly</changefreq>
        <priority>1.0</priority>
    </url>
</urlset>`;
        return new Response(fallbackSitemap, {
            headers: {
                'Content-Type': 'application/xml'
            }
        });
    }
};

export const prerender = true;
