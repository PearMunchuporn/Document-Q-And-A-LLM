
import { useState } from "react";
import { uploadPdf } from "../lib/api";
import type { UploadResponse } from "../types";

type Props = {
  onUploaded: (info: UploadResponse, fileName: string) => void;
  onUploadStart: () => void;
};

export default function UploadBox({ onUploaded, onUploadStart }: Props) {
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  async function handleChange(event: React.ChangeEvent<HTMLInputElement>) {
    const file = event.target.files?.[0];
    if (!file) return;

    onUploadStart();
    setLoading(true);
    setError("");

    try {
      const info = await uploadPdf(file);
      onUploaded(info, file.name);
    } catch (err) {
      setError(err instanceof Error ? err.message : "Upload failed.");
    } finally {
      setLoading(false);
    }
  }

  return (
    <section className="card">
      <h2>1. Upload a PDF</h2>
      <input
        type="file"
        accept="application/pdf"
        onChange={handleChange}
        disabled={loading}
      />
      {loading && (
        <p className="muted">
          Reading your document, Please wait...
        </p>
      )}
      {error && <p className="error">{error}</p>}
    </section>
  );
}
