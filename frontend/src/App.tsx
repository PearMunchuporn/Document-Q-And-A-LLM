
import { useState } from "react";
import ChatBox from "./components/ChatBox";
import UploadBox from "./components/UploadBox";
import type { UploadResponse } from "./types";

type Doc = { id: string; name: string; pages: number };

export default function App() {
  const [doc, setDoc] = useState<Doc | null>(null);

  function handleUploadStart() {
    setDoc(null);
  }

  function handleUploaded(info: UploadResponse, fileName: string) {
    setDoc({
      id: info.document_id,
      name: fileName,
      pages: info.page_count,
    });
  }

  return (
    <main>
      <h1>Ask your PDF</h1>


      <UploadBox
        onUploadStart={handleUploadStart}
        onUploaded={handleUploaded}
      />

      {doc && (
        <>
          <p className="success">
            Indexed {doc.pages} pages from {doc.name}
          </p>

          <ChatBox key={doc.id} documentId={doc.id} />
        </>
      )}
    </main>
  );
}
