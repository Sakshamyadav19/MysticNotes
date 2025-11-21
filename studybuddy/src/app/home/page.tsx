"use client";

import { useEffect, useState } from "react";
import { useRouter } from "next/navigation";
import Link from "next/link";
import ProtectedRoute from "@/components/ProtectedRoute";
import { auth } from "@/lib/auth";

interface StudyPackage {
  id: string;
  title?: string;
  topic?: string;
  createdAt?: string;
  slideCount?: number;
  quizCount?: number;
  flashcardCount?: number;
}

export default function HomePage() {
  const router = useRouter();
  const [packages, setPackages] = useState<StudyPackage[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5001";

  useEffect(() => {
    const fetchPackages = async () => {
      try {
        const token = auth.getToken();
        if (!token) {
          router.push("/auth");
          return;
        }

        const response = await fetch(`${API_BASE_URL}/api/packages`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });
        const data = await response.json();

        if (response.ok) {
          setPackages(data.packages || []);
        } else {
          setError(data.error || "Failed to load study packages");
        }
      } catch (err) {
        console.error("Error fetching packages:", err);
        setError("Failed to load study packages");
      } finally {
        setLoading(false);
      }
    };

    fetchPackages();
  }, [API_BASE_URL, router]);

  const handleLogout = () => {
    auth.removeToken();
    router.push("/");
  };

  const navigateToView = (pkgId: string, view: string) => {
    router.push(`/home/packages/${pkgId}?view=${view}`);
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
              <div className="flex items-center gap-4">
                <Link
                  href="/home/create"
                  className="rounded-lg bg-blue-600 px-4 py-2 text-white transition-colors hover:bg-blue-700"
                >
                  + New Package
                </Link>
                <button
                  onClick={handleLogout}
                  className="rounded-lg border border-gray-300 px-4 py-2 text-gray-700 transition-colors hover:bg-gray-50"
                >
                  Logout
                </button>
              </div>
            </div>
          </div>
        </nav>

        {/* Main Content */}
        <main className="container mx-auto px-6 py-8">
          <div className="mb-8">
            <h1 className="text-3xl font-bold text-gray-900">
              My Study Packages
            </h1>
            <p className="mt-2 text-gray-600">
              Manage and access all your study materials
            </p>
          </div>

          {loading ? (
            <div className="flex items-center justify-center py-20">
              <div className="text-center">
                <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-current border-r-transparent align-[-0.125em] motion-reduce:animate-[spin_1.5s_linear_infinite]"></div>
                <p className="mt-4 text-gray-600">Loading packages...</p>
              </div>
            </div>
          ) : error ? (
            <div className="rounded-lg bg-red-50 p-6 text-center">
              <p className="text-red-600">{error}</p>
            </div>
          ) : packages.length === 0 ? (
            <div className="rounded-xl bg-white p-12 text-center shadow-lg">
              <div className="mb-4 text-6xl">📚</div>
              <h2 className="mb-2 text-2xl font-semibold text-gray-900">
                No study packages yet
              </h2>
              <p className="mb-6 text-gray-600">
                Create your first study package to get started!
              </p>
              <Link
                href="/home/create"
                className="inline-block rounded-lg bg-blue-600 px-6 py-3 font-semibold text-white transition-colors hover:bg-blue-700"
              >
                Create Your First Package
              </Link>
            </div>
          ) : (
            <div className="grid gap-6 md:grid-cols-2 lg:grid-cols-3">
              {packages.map((pkg) => (
                <Link
                  key={pkg.id}
                  href={`/home/packages/${pkg.id}`}
                  className="group rounded-xl bg-white p-6 shadow-lg transition-all hover:shadow-xl"
                >
                  <div className="mb-4 flex items-start justify-between">
                    <div>
                      <h3 className="text-xl font-semibold text-gray-900 group-hover:text-blue-600">
                        {pkg.title || "Untitled Package"}
                      </h3>
                      {pkg.topic && (
                        <p className="mt-1 text-sm text-gray-500">
                          {pkg.topic}
                        </p>
                      )}
                    </div>
                    <div className="text-2xl">📦</div>
                  </div>

                  <div className="mb-4 flex gap-4 text-sm text-gray-600">
                    <div className="flex items-center gap-1">
                      <span>📊</span>
                      <span>{pkg.slideCount || 0} slides</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <span>❓</span>
                      <span>{pkg.quizCount || 0} questions</span>
                    </div>
                    <div className="flex items-center gap-1">
                      <span>🎴</span>
                      <span>{pkg.flashcardCount || 0} cards</span>
                    </div>
                  </div>

                  {pkg.createdAt && (
                    <p className="text-xs text-gray-400">
                      Created{" "}
                      {new Date(pkg.createdAt).toLocaleDateString()}
                    </p>
                  )}

                  <div className="mt-4 text-blue-600 group-hover:underline">
                    View Package →
                  </div>

                  <div className="mt-4 flex flex-wrap gap-2">
                    <button
                      type="button"
                      onClick={(e) => {
                        e.preventDefault();
                        navigateToView(pkg.id, "slides");
                      }}
                      className="rounded-full border border-blue-200 px-4 py-2 text-sm text-blue-700 hover:bg-blue-50"
                    >
                      Slides
                    </button>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.preventDefault();
                        navigateToView(pkg.id, "quiz");
                      }}
                      className="rounded-full border border-purple-200 px-4 py-2 text-sm text-purple-700 hover:bg-purple-50"
                    >
                      Quiz
                    </button>
                    <button
                      type="button"
                      onClick={(e) => {
                        e.preventDefault();
                        navigateToView(pkg.id, "flashcards");
                      }}
                      className="rounded-full border border-pink-200 px-4 py-2 text-sm text-pink-700 hover:bg-pink-50"
                    >
                      Flashcards
                    </button>
                  </div>
                </Link>
              ))}
            </div>
          )}
        </main>
      </div>
    </ProtectedRoute>
  );
}

