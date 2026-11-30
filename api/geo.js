/**
 * /api/geo — which country is this request from?
 *
 * The consent layer needs to know whether the reader is in the EEA, the UK
 * or Switzerland, because that is where Google requires a consent notice
 * before personalised advertising. Cloudflare sets the country header on
 * every request; Vercel sets x-vercel-ip-country once the project has
 * "Include Vercel IP geolocation" enabled.
 *
 * Returns { country, region } where region is true for the CMP regions.
 *
 * (The same handler for Cloudflare Pages lives in functions/geo.js.)
 */

const CMP_COUNTRIES = [
  // EEA
  'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR',
  'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK',
  'SI', 'ES', 'SE',
  // EEA + United Kingdom + Switzerland
  'GB', 'CH',
];

export default function handler(req, res) {
  const headers = req.headers || {};
  const country = String(
    headers['cf-ipcountry'] ||
    headers['x-vercel-ip-country'] ||
    headers['x-country-code'] ||
    ''
  );

  res.setHeader('Content-Type', 'application/json; charset=utf-8');
  res.setHeader('Cache-Control', 'public, max-age=86400');
  res.setHeader('Access-Control-Allow-Origin', '*');
  res.status(200).json({
    country,
    region: CMP_COUNTRIES.includes(country.toUpperCase()),
  });
}
