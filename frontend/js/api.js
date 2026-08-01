const BACKEND_ORIGIN = "http://127.0.0.1:8000";
const API_BASE = ["8000", ""].includes(window.location.port)
  ? window.location.origin
  : BACKEND_ORIGIN;

const token = () => localStorage.getItem("token");

function authHeaders(json = true) {
  const headers = {};
  if (token()) headers.Authorization = `Bearer ${token()}`;
  if (json) headers["Content-Type"] = "application/json";
  return headers;
}

function errorMessage(detail) {
  if (typeof detail === "string") return detail;
  if (Array.isArray(detail)) {
    return detail.map((item) => item.msg || "Invalid value").join("; ");
  }
  return "Request failed";
}

async function api(path, options = {}) {
  const isForm = typeof FormData !== "undefined" && options.body instanceof FormData;
  options.headers = {
    ...authHeaders(!isForm),
    ...(options.headers || {}),
  };

  let response;
  try {
    response = await fetch(`${API_BASE}${path}`, options);
  } catch (_error) {
    throw new Error(
      "Cannot connect to the backend. Run: uvicorn app.main:app --reload"
    );
  }

  let data = {};
  try {
    data = await response.json();
  } catch (_error) {
    data = {};
  }

  if (!response.ok) {
    if (response.status === 401 && !path.includes("/auth/login")) {
      localStorage.removeItem("token");
    }
    throw new Error(errorMessage(data.detail));
  }
  return data;
}

function backendPage(path) {
  window.location.href = `${API_BASE}${path}`;
}

function fileUrl(path, name = "User") {
  if (path) return path.startsWith("http") ? path : `${API_BASE}${path}`;
  const initials = String(name || "User")
    .trim()
    .split(/\s+/)
    .slice(0, 2)
    .map((part) => part[0] || "")
    .join("")
    .toUpperCase() || "U";
  const svg = `<svg xmlns="http://www.w3.org/2000/svg" width="240" height="240"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop stop-color="#8c5cff"/><stop offset="1" stop-color="#41c7ff"/></linearGradient></defs><rect width="240" height="240" rx="120" fill="url(#g)"/><text x="120" y="137" text-anchor="middle" font-family="Arial" font-size="82" font-weight="700" fill="white">${initials}</text></svg>`;
  return `data:image/svg+xml;charset=UTF-8,${encodeURIComponent(svg)}`;
}

function escapeHtml(value = "") {
  return String(value).replace(
    /[&<>'"]/g,
    (character) =>
      ({
        "&": "&amp;",
        "<": "&lt;",
        ">": "&gt;",
        "'": "&#39;",
        '"': "&quot;",
      })[character]
  );
}

function logout() {
  localStorage.removeItem("token");
  backendPage("/login");
}

// When a page was opened through VS Code Live Server, keep internal links on
// the FastAPI server so login tokens and API pages behave consistently.
document.addEventListener("DOMContentLoaded", () => {
  if (window.location.origin === API_BASE) return;
  document.querySelectorAll('a[href^="/"]').forEach((link) => {
    link.href = `${API_BASE}${link.getAttribute("href")}`;
  });
});
