const API_BASE = "/api/v1";

class ApiClient {
  private token: string | null = null;

  constructor() {
    if (typeof window !== "undefined") {
      this.token = localStorage.getItem("token");
    }
  }

  setToken(token: string) {
    this.token = token;
    localStorage.setItem("token", token);
  }

  clearToken() {
    this.token = null;
    localStorage.removeItem("token");
  }

  get isAuthenticated() {
    return !!this.token;
  }

  private headers(extra: Record<string, string> = {}): Record<string, string> {
    const h: Record<string, string> = { "Content-Type": "application/json", ...extra };
    if (this.token) h["Authorization"] = `Bearer ${this.token}`;
    return h;
  }

  private async request(url: string, opts: RequestInit) {
    try {
      const res = await fetch(url, opts);
      if (!res.ok) {
        if (res.status === 502 || res.status === 503) {
          throw new Error(
            "Backend server is not running. Start the backend: run `start-dev.bat` or `python -m uvicorn backend.main:app --port 8000`"
          );
        }
        const body = await res.json().catch(() => ({}));
        throw new Error(body.detail || `Request failed (${res.status})`);
      }
      return res.json();
    } catch (err: any) {
      if (err.message === "Failed to fetch") {
        throw new Error("Cannot connect to server. Make sure the backend is running on port 8000.");
      }
      throw err;
    }
  }

  async get(path: string, params?: Record<string, string>) {
    const url = new URL(`${API_BASE}${path}`, window.location.origin);
    if (params) Object.entries(params).forEach(([k, v]) => url.searchParams.set(k, v));
    return this.request(url.toString(), { headers: this.headers() });
  }

  async post(path: string, body?: Record<string, any>, asForm = false) {
    const opts: RequestInit = { method: "POST" };
    if (asForm) {
      const form = new URLSearchParams();
      if (body) Object.entries(body).forEach(([k, v]) => form.set(k, String(v)));
      opts.body = form.toString();
      opts.headers = this.headers({ "Content-Type": "application/x-www-form-urlencoded" });
    } else {
      opts.body = body ? JSON.stringify(body) : undefined;
      opts.headers = this.headers();
    }
    return this.request(`${API_BASE}${path}`, opts);
  }

  async put(path: string, body?: Record<string, any>) {
    return this.request(`${API_BASE}${path}`, {
      method: "PUT",
      headers: this.headers(),
      body: body ? JSON.stringify(body) : undefined,
    });
  }

  async patch(path: string, body?: Record<string, any>) {
    return this.request(`${API_BASE}${path}`, {
      method: "PATCH",
      headers: this.headers(),
      body: body ? JSON.stringify(body) : undefined,
    });
  }

  async delete(path: string) {
    return this.request(`${API_BASE}${path}`, {
      method: "DELETE",
      headers: this.headers(),
    });
  }

  async upload(path: string, formData: FormData) {
    const headers: Record<string, string> = {};
    if (this.token) headers["Authorization"] = `Bearer ${this.token}`;
    return this.request(`${API_BASE}${path}`, {
      method: "POST",
      headers,
      body: formData,
    });
  }

}

export const api = new ApiClient();
