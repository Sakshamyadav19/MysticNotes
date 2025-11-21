"use client";

import { useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import ProtectedRoute from "@/components/ProtectedRoute";
import { auth } from "@/lib/auth";

export default function CreatePackagePage() {
  const router = useRouter();
  const [topic, setTopic] = useState("");
  const [file, setFile] = useState<File | null>(null);
  const [url, setUrl] = useState("");
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5001";

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError("");

    try {
      const token = auth.getToken();
      if (!token) {
        router.push("/auth");
        return;
      }

      const formData = new FormData();
      if (file) formData.append("file", file);
      if (url) formData.append("url", url);
      if (topic) formData.append("topic", topic);

      const response = await fetch(`${API_BASE_URL}/api/packages`, {
        method: "POST",
        headers: {
          Authorization: `Bearer ${token}`,
        },
        body: formData,
      });

      const data = await response.json();
      if (!response.ok) {
        setError(data.error || "Failed to create package.");
        return;
      }

      setSuccess("Package generated successfully!");
      setTopic("");
      setFile(null);
      setUrl("");
      router.push(`/home/packages/${data.packageId}`);
    } catch (err) {
      setError("Failed to create package. Please try again.");
      console.error(err);
    } finally {
      setLoading(false);
    }
  };

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
        {/* Navigation */}
        <nav className="border-b border-gray-200 bg-white">
          <div className="container mx-auto px-6 py-4">
            <div className="flex items-center justify-between">
              <Link href="/home" className="text-2xl font-bold text-gray-900">
                StudyBuddy
              </Link>
              <Link
                href="/home"
                className="text-gray-600 hover:text-gray-900"
              >
                ← Back to Packages
              </Link>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="container mx-auto max-w-2xl px-6 py-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900">
              Create New Study Package
            </h1>
            <p className="mt-2 text-gray-600">
              Upload a PDF, text file, or paste a URL to generate your study
              materials
            </p>
          </div>

          <div className="rounded-xl bg-white p-8 shadow-lg">
            <form onSubmit={handleSubmit} className="space-y-6">
              {error && (
                <div className="rounded-lg bg-red-50 p-4 text-sm text-red-600">
                  {error}
                </div>
              )}
              {success && (
                <div className="rounded-lg bg-green-50 p-4 text-sm text-green-700">
                  {success}
                </div>
              )}

              <div>
                <label
                  htmlFor="topic"
                  className="mb-2 block text-sm font-medium text-gray-700"
                >
                  Topic (Optional)
                </label>
                <input
                  id="topic"
                  type="text"
                  value={topic}
                  onChange={(e) => setTopic(e.target.value)}
                  className="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                  placeholder="e.g., Introduction to Computer Networks"
                />
              </div>

              <div>
                <label
                  htmlFor="file"
                  className="mb-2 block text-sm font-medium text-gray-700"
                >
                  Upload File (PDF or Text)
                </label>
                <input
                  id="file"
                  type="file"
                  accept=".pdf,.txt,.doc,.docx"
                  onChange={(e) => setFile(e.target.files?.[0] || null)}
                  className="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                />
                {file && (
                  <p className="mt-2 text-sm text-gray-600">
                    Selected: {file.name}
                  </p>
                )}
              </div>

              <div className="relative">
                <div className="absolute inset-0 flex items-center">
                  <div className="w-full border-t border-gray-300"></div>
                </div>
                <div className="relative flex justify-center text-sm">
                  <span className="bg-white px-2 text-gray-500">or</span>
                </div>
              </div>

              <div>
                <label
                  htmlFor="url"
                  className="mb-2 block text-sm font-medium text-gray-700"
                >
                  URLs (comma or newline separated)
                </label>
                <input
                  id="url"
                  type="url"
                  value={url}
                  onChange={(e) => setUrl(e.target.value)}
                  className="w-full rounded-lg border border-gray-300 px-4 py-3 focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-200"
                  placeholder="https://example.com/article, https://docs.example.com"
                />
              </div>

              <div className="rounded-lg bg-blue-50 p-4 text-sm text-blue-800">
                <p className="font-medium">Note:</p>
                <p className="mt-1 text-blue-700">
                  You can upload a file and/or paste multiple URLs (separated by commas or new lines). We’ll combine all sources, scrape web pages with Lightpanda, and generate slides, quizzes, and flashcards automatically.
                </p>
              </div>

              <button
                type="submit"
                disabled={loading || (!file && !url)}
                className="w-full rounded-lg bg-blue-600 px-4 py-3 font-semibold text-white transition-colors hover:bg-blue-700 disabled:cursor-not-allowed disabled:opacity-50"
              >
                {loading ? "Processing..." : "Generate Study Package"}
              </button>
            </form>
          </div>
        </main>
      </div>
    </ProtectedRoute>
  );
}

