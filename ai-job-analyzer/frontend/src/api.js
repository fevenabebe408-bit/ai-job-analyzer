const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function uploadCV(file) {
  const form = new FormData();
  form.append("file", file);
  const res = await fetch(`${API}/upload-cv`, { method: "POST", body: form });
  if (!res.ok) {
    const err = await res.json().catch(() => ({}));
    throw new Error(err.detail || "Upload failed");
  }
  return res.json();
}

export async function sendChat(message, cvId) {
  const res = await fetch(`${API}/chat`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ message, cv_id: cvId }),
  });
  if (!res.ok) throw new Error("Chat failed");
  return res.json();
}
