// No database credentials or email-service secrets belong in this module.
// Requests are same-origin; Vite and Vercel forward them to the existing API.
export class APIError extends Error {
  constructor(message, status) { super(message); this.status = status; }
}
export async function request(path, { method = 'GET', token, body } = {}) {
  const headers = { Accept: 'application/json' };
  if (body !== undefined) headers['Content-Type'] = 'application/json';
  if (token) headers.Authorization = 'Bearer ' + token;
  let response;
  try {
    response = await fetch('/api' + path, {
      method, headers, body: body === undefined ? undefined : JSON.stringify(body),
      cache: 'no-store', credentials: 'omit', redirect: 'error',
      signal: AbortSignal.timeout(75000)
    });
  } catch (error) {
    throw new APIError(error.name === 'TimeoutError' ? 'The server took too long. Try again shortly.' : 'Could not connect to FinTrack. Please try again.');
  }
  let data;
  try { data = await response.json(); } catch { throw new APIError('Unexpected API response.', response.status); }
  if (!response.ok) throw new APIError(typeof data.detail === 'string' ? data.detail : 'Request failed. Please try again.', response.status);
  return data;
}
export async function loadWorkspace(token) {
  const get = path => request(path, {token});
  const [expenses, budgets, stats] = await Promise.all(['/expenses','/budgets','/analytics/statistics'].map(get));
  const [category, monthly, median] = await Promise.all(['/analytics/category','/analytics/monthly','/analytics/median'].map(get));
  const growth = await get('/analytics/growth');
  return {expenses, budgets, stats, category, monthly, median: median.median, growth};
}
