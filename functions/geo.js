/**
 * /geo — which country is this request from?
 *
 * The consent layer needs to know whether the reader is in the EEA, the UK
 * or Switzerland, because that is where Google requires a consent notice
 * before personalised advertising. Cloudflare sets the country on every
 * request; Vercel sets it on the geolocation header once the project has
 * "Include Vercel IP geolocation" enabled.
 *
 * Returns { country, region } where region is true for the CMP regions.
 */

const CMP_COUNTRIES = [
  // EEA
  'AT', 'BE', 'BG', 'HR', 'CY', 'CZ', 'DK', 'EE', 'FI', 'FR', 'DE', 'GR',
  'HU', 'IE', 'IT', 'LV', 'LT', 'LU', 'MT', 'NL', 'PL', 'PT', 'RO', 'SK',
  'SI', 'ES', 'SE',
  // EEA + United Kingdom + Switzerland
  'GB', 'CH',
];

export function onRequest(context) {
  const request = context.request;

  const headers = request.headers;
  const country =
    headers.get('cf-ipcountry') ||
    headers.get('x-vercel-ip-country') ||
    headers.get('x-country-code') ||
    '';

  const region = CMP_COUNTRIES.includes(country.toUpperCase());

  return new Response(
    JSON.stringify({ country, region }),
    {
      headers: {
        'Content-Type': 'application/json; charset=utf-8',
        'Cache-Control': 'public, max-age=86400',
        'Access-Control-Allow-Origin': '*',
      },
    }
  );
}
