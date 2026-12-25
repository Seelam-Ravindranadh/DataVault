export async function safeGet(request) {
  try {
    const { data } = await request();
    return { data, error: null };
  } catch (error) {
    const detail = error.response?.data?.detail || error.message || 'Unable to load data.';
    return { data: null, error: typeof detail === 'string' ? detail : 'Unable to load data.' };
  }
}
