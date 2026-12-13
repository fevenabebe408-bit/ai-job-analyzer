import { useState } from "react";
import { uploadCV } from "./api.js";

export default function CVUpload({ onResult }) {
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  async function handleChange(e) {
    const file = e.target.files[0];
    if (!file) return;
    setLoading(true);
    setMessage("");
    try {
      const data = await uploadCV(file);
      if (!data.is_cv) {
        setMessage(data.message);   // "Please upload your CV again"
        onResult(null);
      } else {
        onResult(data);
      }
    } catch (err) {
      setMessage(err.message);
    } finally {
      setLoading(false);
      e.target.value = "";
    }
  }

  return (
    <div className="card">
      <h2>1. Upload CV</h2>
      <input type="file" accept=".pdf,.docx,.txt" onChange={handleChange} disabled={loading} />
      {loading && <p>Analyzing...</p>}
      {message && <p className="error">{message}</p>}
    </div>
  );
}
