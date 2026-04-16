"use client";

import { useState, useEffect } from "react";
import { apiFetch } from "@/lib/api";
import Link from "next/link";

interface Resource {
  id: number;
  title: string;
  status: string;
  created_at: string;
}

export default function ResourcesPage() {
// ... existing state ...
  const [resources, setResources] = useState<Resource[]>([]);
  const [isLoading, setIsLoading] = useState(true);
  const [uploading, setUploading] = useState(false);
  const [title, setTitle] = useState("");
  const [file, setFile] = useState<File | null>(null);

  const fetchResources = async () => {
    try {
      const response = await apiFetch("/api/v1/resources/");
      if (response.ok) {
        const data = await response.json();
        setResources(data);
      }
    } catch (error) {
      console.error("Failed to fetch resources", error);
    } finally {
      setIsLoading(false);
    }
  };

  useEffect(() => {
    fetchResources();
    const interval = setInterval(fetchResources, 5000); // Poll for status updates
    return () => clearInterval(interval);
  }, []);

  const handleUpload = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!file || !title) return;

    setUploading(true);
    const formData = new FormData();
    formData.append("title", title);
    formData.append("file", file);

    try {
      const response = await apiFetch("/api/v1/resources/upload", {
        method: "POST",
        body: formData,
      });
      
      if (response.ok) {
        setTitle("");
        setFile(null);
        fetchResources();
      }
    } catch (error) {
      console.error("Upload failed", error);
    } finally {
      setUploading(false);
    }
  };

  const handleDelete = async (id: number) => {
    if (!confirm("Are you sure you want to delete this resource?")) return;
    
    try {
      const response = await apiFetch(`/api/v1/resources/${id}`, {
        method: "DELETE",
      });
      if (response.ok) {
        fetchResources();
      }
    } catch (error) {
      console.error("Delete failed", error);
    }
  };

  return (
    <div className="dashboard-container">
      <aside className="sidebar">
        <Link href="/" style={{ textDecoration: 'none' }}>
          <h2 style={{ fontSize: '1.5rem', fontWeight: 800, background: 'linear-gradient(to right, #818cf8, #4f46e5)', WebkitBackgroundClip: 'text', WebkitTextFillColor: 'transparent' }}>
            UPSC Engine
          </h2>
        </Link>
        <nav style={{ display: 'flex', flexDirection: 'column', gap: '0.5rem' }}>
          <Link href="/">
            <button style={{ width: '100%', textAlign: 'left', background: 'transparent', opacity: 0.6 }}>🏠 Dashboard</button>
          </Link>
          <button style={{ width: '100%', textAlign: 'left', background: 'rgba(255,255,255,0.05)', border: '1px solid var(--glass-border)' }}>📚 Resources</button>
        </nav>
      </aside>

      <main className="main-content">
        <header>
          <h1 style={{ fontSize: '1.75rem', fontWeight: 700 }}>Material Library</h1>
          <p style={{ opacity: 0.6 }}>Manage your study materials and tracking processing</p>
        </header>

        <section style={{ background: 'var(--glass)', border: '1px solid var(--glass-border)', padding: '1.5rem', borderRadius: '1.25rem' }}>
          <h3 style={{ marginBottom: '1rem', fontSize: '1.1rem' }}>Upload New Material</h3>
          <form onSubmit={handleUpload} style={{ display: 'flex', gap: '1rem', alignItems: 'flex-end' }}>
            <div style={{ flex: 1 }}>
              <label style={{ display: 'block', fontSize: '0.8rem', opacity: 0.6, marginBottom: '0.4rem' }}>Title</label>
              <input type="text" value={title} onChange={(e) => setTitle(e.target.value)} placeholder="e.g., Laxmikanth Chapter 5" required />
            </div>
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', opacity: 0.6, marginBottom: '0.4rem' }}>File (PDF)</label>
              <input type="file" accept=".pdf" onChange={(e) => setFile(e.target.files?.[0] || null)} required style={{ padding: '0.6rem' }} />
            </div>
            <button type="submit" disabled={uploading}>
              {uploading ? "Uploading..." : "Upload PDF"}
            </button>
          </form>
        </section>

        <section style={{ marginTop: '1rem' }}>
          <table style={{ width: '100%', borderCollapse: 'collapse', background: 'var(--glass)', borderRadius: '1rem', overflow: 'hidden' }}>
            <thead style={{ background: 'rgba(255,255,255,0.02)' }}>
              <tr>
                <th style={{ textAlign: 'left', padding: '1rem', fontSize: '0.85rem', opacity: 0.6 }}>Title</th>
                <th style={{ textAlign: 'left', padding: '1rem', fontSize: '0.85rem', opacity: 0.6 }}>Status</th>
                <th style={{ textAlign: 'left', padding: '1rem', fontSize: '0.85rem', opacity: 0.6 }}>Added On</th>
                <th style={{ textAlign: 'right', padding: '1rem', fontSize: '0.85rem', opacity: 0.6 }}>Actions</th>
              </tr>
            </thead>
            <tbody>
              {resources.length === 0 && !isLoading && (
                <tr>
                  <td colSpan={4} style={{ textAlign: 'center', padding: '3rem', opacity: 0.5 }}>No materials uploaded yet.</td>
                </tr>
              )}
              {resources.map((res) => (
                <tr key={res.id} style={{ borderTop: '1px solid var(--glass-border)' }}>
                  <td style={{ padding: '1rem', fontWeight: 500 }}>{res.title}</td>
                  <td style={{ padding: '1rem' }}>
                    <span style={{ 
                      padding: '0.25rem 0.6rem', 
                      borderRadius: '0.5rem', 
                      fontSize: '0.75rem', 
                      fontWeight: 600,
                      background: res.status === 'COMPLETED' ? 'rgba(34, 197, 94, 0.1)' : res.status === 'FAILED' ? 'rgba(239, 68, 68, 0.1)' : 'rgba(255, 255, 255, 0.05)',
                      color: res.status === 'COMPLETED' ? 'var(--success)' : res.status === 'FAILED' ? 'var(--danger)' : 'inherit',
                      border: '1px solid currentColor'
                    }}>
                      {res.status}
                    </span>
                  </td>
                  <td style={{ padding: '1rem', opacity: 0.6, fontSize: '0.85rem' }}>{new Date(res.created_at).toLocaleDateString()}</td>
                  <td style={{ padding: '1rem', textAlign: 'right' }}>
                    <button onClick={() => handleDelete(res.id)} style={{ padding: '0.4rem 0.8rem', background: 'rgba(239, 68, 68, 0.1)', color: 'var(--danger)', fontSize: '0.8rem' }}>Delete</button>
                  </td>
                </tr>
              ))}
            </tbody>
          </table>
        </section>
      </main>
    </div>
  );
}
