"use client";

import { useState } from "react";
import { api, type DocumentSummary } from "@/lib/api";
import { useAuth } from "@/lib/auth-context";
import { useLiveQuery } from "@/lib/useLiveQuery";
import { Card } from "@/components/Card";
import { NavBar } from "@/components/NavBar";

export default function DocumentsPage() {
  const { session } = useAuth();
  const [documents, setDocuments] = useState<DocumentSummary[]>([]);

  useLiveQuery(() => {
    if (!session) return;
    api.listMyDocuments(session.token).then(setDocuments).catch(() => setDocuments([]));
  }, [session]);

  if (!session) return null;

  return (
    <main className="mx-auto max-w-md space-y-4 p-6 pt-20">
      <h1 className="text-2xl font-semibold text-navy-deep">Documents</h1>

      {documents.length === 0 && <p className="text-sm text-text-muted">No documents uploaded yet.</p>}

      {documents.map((document) => (
        <Card key={document.id} className="flex items-center justify-between">
          <span className="text-sm font-medium text-navy-deep">{document.filename}</span>
          <a
            href={document.download_url}
            target="_blank"
            rel="noreferrer"
            className="text-sm font-medium text-navy underline"
          >
            Download
          </a>
        </Card>
      ))}

      <NavBar />
    </main>
  );
}
