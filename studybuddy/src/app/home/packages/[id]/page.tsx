"use client";

import { useEffect, useMemo, useRef, useState } from "react";
import { useParams, useRouter, useSearchParams } from "next/navigation";
import Link from "next/link";
import Image from "next/image";
import ProtectedRoute from "@/components/ProtectedRoute";
import { auth } from "@/lib/auth";

interface Slide {
  index: number;
  title: string;
  body: string;
  bulletPoints: string[];
  imageUrl?: string;
}

interface QuizQuestion {
  id: string;
  question: string;
  options: string[];
  correctIndex: number;
  explanation: string;
}

interface Flashcard {
  id: string;
  front: string;
  back: string;
}

interface PackageDetail {
  id: string;
  title: string;
  topic: string;
  summary: string;
  slides: Slide[];
  quiz: QuizQuestion[];
  flashcards: Flashcard[];
  createdAt: string;
}

export default function PackageDetailPage() {
  const params = useParams<{ id: string }>();
  const router = useRouter();
  const searchParams = useSearchParams();
  const initialView =
    (searchParams?.get("view") as "intro" | "slides" | "quiz" | "flashcards" | null) || "slides";

  const [pkg, setPkg] = useState<PackageDetail | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [slideIndex, setSlideIndex] = useState(0);
  const [flashcardIndex, setFlashcardIndex] = useState(0);
  const [showFlashcardBack, setShowFlashcardBack] = useState(false);
  const [quizIndex, setQuizIndex] = useState(0);
  const [selectedOption, setSelectedOption] = useState<number | null>(null);
  const [quizFeedback, setQuizFeedback] = useState<string | null>(null);
  const [isAnswerCorrect, setIsAnswerCorrect] = useState<boolean | null>(null);
  const [activeSection, setActiveSection] = useState<"intro" | "slides" | "quiz" | "flashcards">(
    initialView
  );

  const API_BASE_URL = process.env.NEXT_PUBLIC_API_URL || "http://localhost:5001";
  const introRef = useRef<HTMLDivElement | null>(null);
  const slidesRef = useRef<HTMLDivElement | null>(null);
  const quizRef = useRef<HTMLDivElement | null>(null);
  const flashcardsRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    const fetchPackage = async () => {
      try {
        const token = auth.getToken();
        if (!token) {
          router.push("/auth");
          return;
        }

        const response = await fetch(`${API_BASE_URL}/api/packages/${params.id}`, {
          headers: {
            Authorization: `Bearer ${token}`,
          },
        });
        const data = await response.json();
        if (response.ok) {
          setPkg({
            ...data,
            slides: data.slides || [],
            quiz: data.quiz || [],
            flashcards: data.flashcards || [],
          });
        } else {
          setError(data.error || "Failed to load package");
        }
      } catch (err) {
        console.error("Error loading package:", err);
        setError("Failed to load package");
      } finally {
        setLoading(false);
      }
    };

    if (params?.id) {
      fetchPackage();
    }
  }, [API_BASE_URL, params?.id, router]);

  useEffect(() => {
    setActiveSection(initialView);
  }, [initialView]);

  useEffect(() => {
    const map = {
      intro: introRef,
      slides: slidesRef,
      quiz: quizRef,
      flashcards: flashcardsRef,
    } as const;
    const targetRef = map[activeSection];
    if (targetRef?.current) {
      targetRef.current.scrollIntoView({ behavior: "smooth", block: "start" });
    }
  }, [activeSection, pkg]);

  if (!params?.id) {
    return null;
  }

  const currentSlide = useMemo(() => pkg?.slides?.[slideIndex], [pkg, slideIndex]);
  const currentFlashcard = useMemo(
    () => pkg?.flashcards?.[flashcardIndex],
    [pkg, flashcardIndex]
  );
  const currentQuestion = useMemo(() => pkg?.quiz?.[quizIndex], [pkg, quizIndex]);

  const handleAnswer = (optionIndex: number) => {
    if (!pkg || !currentQuestion) return;
    setSelectedOption(optionIndex);
    const correct = optionIndex === currentQuestion.correctIndex;
    setIsAnswerCorrect(correct);
    setQuizFeedback(
      correct ? "Correct! Great job." : `Incorrect. ${currentQuestion.explanation}`
    );

    fetch(`${API_BASE_URL}/api/packages/${pkg.id}/quiz/answer`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${auth.getToken()}`,
      },
      body: JSON.stringify({
        questionId: currentQuestion.id,
        chosenIndex: optionIndex,
      }),
    }).catch(() => null);
  };

  const nextQuestion = () => {
    if (!pkg || pkg.quiz.length === 0) return;
    setSelectedOption(null);
    setQuizFeedback(null);
    setIsAnswerCorrect(null);
    setQuizIndex((prev) => (prev + 1) % pkg.quiz.length);
  };

  const flipFlashcard = () => {
    setShowFlashcardBack((prev) => !prev);
  };

  const nextFlashcard = () => {
    if (!pkg || pkg.flashcards.length === 0) return;
    setShowFlashcardBack(false);
    setFlashcardIndex((prev) => (prev + 1) % pkg.flashcards.length);
  };

  const prevFlashcard = () => {
    if (!pkg || pkg.flashcards.length === 0) return;
    setShowFlashcardBack(false);
    setFlashcardIndex((prev) =>
      prev === 0 ? pkg.flashcards.length - 1 : prev - 1
    );
  };

  const prevSlide = () => {
    if (!pkg || pkg.slides.length === 0) return;
    setSlideIndex((prev) => (prev === 0 ? pkg.slides.length - 1 : prev - 1));
  };

  const nextSlide = () => {
    if (!pkg || pkg.slides.length === 0) return;
    setSlideIndex((prev) => (prev + 1) % pkg.slides.length);
  };

  return (
    <ProtectedRoute>
      <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
        <nav className="border-b border-gray-200 bg-white">
          <div className="container mx-auto px-6 py-4 flex items-center justify-between">
            <Link href="/home" className="text-xl font-semibold text-gray-900">
              ← Back to Packages
            </Link>
            <Link
              href="/home/create"
              className="rounded-lg bg-blue-600 px-4 py-2 text-white transition-colors hover:bg-blue-700"
            >
              + New Package
            </Link>
          </div>
        </nav>

        <main className="container mx-auto px-6 py-8">
          {loading ? (
            <div className="flex items-center justify-center py-20">
              <div className="text-center">
                <div className="inline-block h-8 w-8 animate-spin rounded-full border-4 border-solid border-current border-r-transparent align-[-0.125em] motion-reduce:animate-[spin_1.5s_linear_infinite]"></div>
                <p className="mt-4 text-gray-600">Loading package...</p>
              </div>
            </div>
          ) : error ? (
            <div className="rounded-lg bg-red-50 p-6 text-center text-red-600">{error}</div>
          ) : pkg ? (
            <div className="space-y-8">
              {/* Section selector */}
              <div className="flex flex-wrap gap-3 rounded-2xl bg-white/80 p-4 shadow">
                {[
                  { key: "intro", label: "Intro" },
                  { key: "slides", label: "Slides" },
                  { key: "quiz", label: "Quiz" },
                  { key: "flashcards", label: "Flashcards" },
                ].map((tab) => (
                  <button
                    key={tab.key}
                    onClick={() => setActiveSection(tab.key as typeof activeSection)}
                    className={`rounded-full px-4 py-2 text-sm font-medium transition ${activeSection === tab.key
                        ? "bg-blue-600 text-white shadow"
                        : "bg-white text-gray-600 hover:bg-gray-100"
                      }`}
                  >
                    {tab.label}
                  </button>
                ))}
              </div>

              {/* Intro only */}
              {activeSection === "intro" && (
                <section ref={introRef} className="rounded-2xl bg-white p-8 shadow-lg">
                  <h1 className="text-3xl font-bold text-gray-900">{pkg.title}</h1>
                  <p className="mt-2 text-gray-600">{pkg.topic}</p>
                  <p className="mt-4 text-gray-700">{pkg.summary}</p>
                  {pkg.createdAt && (
                    <p className="mt-4 text-sm text-gray-400">
                      Created {new Date(pkg.createdAt).toLocaleString()}
                    </p>
                  )}
                </section>
              )}

              {/* Slides only */}
              {activeSection === "slides" && (
                <section ref={slidesRef} className="rounded-2xl bg-white p-8 shadow-lg">
                  <div className="mb-6 flex items-center justify-between">
                    <div>
                      <p className="text-sm uppercase tracking-wide text-blue-600">Section 1</p>
                      <h2 className="text-2xl font-semibold text-gray-900">Slides</h2>
                    </div>
                    <div className="text-sm text-gray-500">
                      Slide {pkg.slides.length ? slideIndex + 1 : 0} of {pkg.slides.length}
                    </div>
                  </div>

                  {currentSlide ? (
                    <div className="rounded-2xl border border-gray-100 bg-gradient-to-br from-white to-blue-50 p-8 shadow-inner">
                      <p className="text-sm font-medium text-blue-600 mb-2 uppercase tracking-wide">
                        {pkg.topic}
                      </p>
                      <h3 className="text-2xl font-semibold text-gray-900">{currentSlide.title}</h3>

                      {currentSlide.imageUrl && (
                        <div className="relative mb-6 mt-4 h-64 w-full overflow-hidden rounded-xl shadow-sm">
                          <Image
                            src={currentSlide.imageUrl}
                            alt={currentSlide.title}
                            fill
                            className="object-cover"
                            sizes="(max-width: 768px) 100vw, (max-width: 1200px) 50vw, 33vw"
                          />
                        </div>
                      )}

                      <p className="mt-4 text-gray-700 leading-relaxed">{currentSlide.body}</p>
                      <div className="mt-6 rounded-xl bg-white/80 p-4">
                        <p className="text-sm font-semibold text-gray-800">Key Points</p>
                        <ul className="mt-3 list-disc space-y-1 pl-5 text-gray-600">
                          {currentSlide.bulletPoints.map((point) => (
                            <li key={point}>{point}</li>
                          ))}
                        </ul>
                      </div>
                      {pkg.slides.length > 1 && (
                        <div className="mt-8 flex items-center justify-between">
                          <button
                            onClick={prevSlide}
                            className="rounded-full border border-gray-200 px-4 py-2 text-gray-700 hover:bg-gray-50"
                          >
                            ← Previous
                          </button>
                          <button
                            onClick={nextSlide}
                            className="rounded-full bg-blue-600 px-4 py-2 text-white hover:bg-blue-700"
                          >
                            Next →
                          </button>
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="text-gray-500">No slides available.</p>
                  )}
                </section>
              )}

              {/* Quiz only */}
              {activeSection === "quiz" && (
                <section ref={quizRef} className="rounded-2xl bg-white p-8 shadow-lg">
                  <div className="mb-6 flex items-center justify-between">
                    <div>
                      <p className="text-sm uppercase tracking-wide text-purple-600">Section 2</p>
                      <h2 className="text-2xl font-semibold text-gray-900">Quiz</h2>
                    </div>
                    <span className="text-sm text-gray-500">
                      Question {pkg.quiz.length ? quizIndex + 1 : 0} of {pkg.quiz.length}
                    </span>
                  </div>
                  {currentQuestion ? (
                    <div className="rounded-2xl border border-gray-100 p-6">
                      <h3 className="text-xl font-semibold text-gray-900">
                        {currentQuestion.question}
                      </h3>
                      <div className="mt-6 space-y-3">
                        {currentQuestion.options.map((option, idx) => (
                          <button
                            key={idx}
                            onClick={() => handleAnswer(idx)}
                            className={`w-full rounded-xl border px-4 py-3 text-left text-gray-900 transition ${selectedOption === idx
                                ? isAnswerCorrect
                                  ? "border-green-300 bg-green-50"
                                  : "border-red-300 bg-red-50"
                                : "border-gray-200 hover:border-blue-200 hover:bg-blue-50"
                              }`}
                          >
                            {option}
                          </button>
                        ))}
                      </div>
                      {quizFeedback && (
                        <div
                          className={`mt-4 rounded-xl px-4 py-3 text-sm ${isAnswerCorrect
                              ? "bg-green-50 text-green-700"
                              : "bg-red-50 text-red-700"
                            }`}
                        >
                          {quizFeedback}
                        </div>
                      )}
                      {pkg.quiz.length > 1 && (
                        <div className="mt-6 flex justify-end">
                          <button
                            onClick={nextQuestion}
                            className="rounded-full bg-purple-600 px-5 py-2 text-white hover:bg-purple-700"
                          >
                            Next Question →
                          </button>
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="text-gray-500">No quiz questions.</p>
                  )}
                </section>
              )}

              {/* Flashcards only */}
              {activeSection === "flashcards" && (
                <section ref={flashcardsRef} className="rounded-2xl bg-white p-8 shadow-lg">
                  <div className="mb-6 flex items-center justify-between">
                    <div>
                      <p className="text-sm uppercase tracking-wide text-pink-600">Section 3</p>
                      <h2 className="text-2xl font-semibold text-gray-900">Flashcards</h2>
                    </div>
                    <span className="text-sm text-gray-500">
                      Card {pkg.flashcards.length ? flashcardIndex + 1 : 0} of{" "}
                      {pkg.flashcards.length}
                    </span>
                  </div>
                  {currentFlashcard ? (
                    <div className="flex flex-col items-center gap-6 text-center">
                      <div
                        className="h-64 w-full max-w-md [perspective:1200px]"
                        onClick={flipFlashcard}
                      >
                        <div
                          className={`relative h-full w-full cursor-pointer rounded-3xl border border-dashed border-blue-200 bg-gradient-to-br from-white to-blue-100 p-6 text-center text-gray-900 shadow-inner transition hover:border-blue-400 [transform-style:preserve-3d] duration-500 ${showFlashcardBack ? "rotate-y-180" : ""
                            }`}
                        >
                          <div className="absolute inset-0 flex flex-col items-center justify-center px-4 text-center text-blue-600 [backface-visibility:hidden]">
                            <p className="text-xs uppercase tracking-wide">Front</p>
                            <p className="mt-4 text-lg font-semibold text-gray-900 break-words max-h-40 overflow-y-auto">
                              {currentFlashcard.front}
                            </p>
                            <p className="mt-3 text-sm text-gray-500">(Tap to flip)</p>
                          </div>
                          <div className="absolute inset-0 flex flex-col items-center justify-center px-4 text-center text-pink-600 [backface-visibility:hidden] rotate-y-180">
                            <p className="text-xs uppercase tracking-wide">Back</p>
                            <p className="mt-4 text-lg font-semibold text-gray-900 break-words max-h-40 overflow-y-auto">
                              {currentFlashcard.back}
                            </p>
                            <p className="mt-3 text-sm text-gray-500">(Tap to flip)</p>
                          </div>
                        </div>
                      </div>
                      {pkg.flashcards.length > 1 && (
                        <div className="flex items-center gap-4">
                          <button
                            onClick={prevFlashcard}
                            className="rounded-full border border-gray-200 px-4 py-2 text-gray-700 hover:bg-gray-50"
                          >
                            ← Previous
                          </button>
                          <button
                            onClick={nextFlashcard}
                            className="rounded-full bg-pink-600 px-4 py-2 text-white hover:bg-pink-700"
                          >
                            Next →
                          </button>
                        </div>
                      )}
                    </div>
                  ) : (
                    <p className="text-gray-500">No flashcards available.</p>
                  )}
                </section>
              )}
            </div>
          ) : null}
        </main>
      </div>
    </ProtectedRoute>
  );
}

