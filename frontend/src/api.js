import { useCallback, useEffect, useState } from "react";

export const getToken = () => sessionStorage.getItem("token");
export const setToken = (token) => sessionStorage.setItem("token", token);
export const clearToken = () => sessionStorage.removeItem("token");

/** One helper for every request: adds the token, sends JSON, throws readable errors. */
export async function api(path, { method = "GET", body } = {}) {
  const headers = {};
  if (getToken()) headers.Authorization = `Bearer ${getToken()}`;
  const isFile = body instanceof FormData;
  if (body && !isFile) headers["Content-Type"] = "application/json";

  const response = await fetch(`/api${path}`, {
    method,
    headers,
    body: body && !isFile ? JSON.stringify(body) : body,
  });
  if (response.status === 204) return null;

  const data = await response.json().catch(() => ({}));
  if (!response.ok) {
    if (response.status === 401 && path !== "/login") {
      clearToken();
      window.location.assign("/login");
    }
    const detail = Array.isArray(data.detail) ? data.detail.map((d) => d.msg).join(", ") : data.detail;
    throw new Error(detail || "Something went wrong. Is the backend running?");
  }
  return data;
}

/** Load data when a page opens; call reload() after a change. */
export function useLoad(path) {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");
  const reload = useCallback(
    () => api(path).then((d) => { setData(d); setError(""); }).catch((e) => setError(e.message)),
    [path]
  );
  useEffect(() => { reload(); }, [reload]);
  return { data, error, reload, setData };
}
