// the API answers errors with {detail: 'code'} or {detail: {code: 'format', line: 3, ...}}
export class ApiError extends Error {
  status: number;
  code: string;
  data: Record<string, string | number>;

  constructor(status: number, detail: unknown) {
    const data = typeof detail === 'object' && detail !== null ? (detail as Record<string, string | number>) : {};
    const code = typeof detail === 'string' ? detail : String(data.code ?? '');
    super(`${status} ${code}`);
    this.status = status;
    this.code = code;
    this.data = data;
  }
}

export async function request<T>(url: string, init: RequestInit = {}): Promise<T> {
  const response = await fetch(url, init);
  if (!response.ok) {
    const error = (await response.json().catch(() => ({}))) as { detail?: unknown };
    throw new ApiError(response.status, error.detail);
  }
  return (await response.json()) as T;
}
