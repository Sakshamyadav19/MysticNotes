import Link from "next/link";

export default function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 via-white to-purple-50">
      {/* Navigation */}
      <nav className="container mx-auto px-6 py-6">
        <div className="flex items-center justify-between">
          <div className="text-2xl font-bold text-gray-900">StudyBuddy</div>
          <Link
            href="/auth"
            className="rounded-lg bg-blue-600 px-6 py-2 text-white transition-colors hover:bg-blue-700"
          >
            Get Started
          </Link>
        </div>
      </nav>

      {/* Hero Section */}
      <main className="container mx-auto px-6 py-20">
        <div className="mx-auto max-w-4xl text-center">
          <h1 className="mb-6 text-5xl font-bold text-gray-900 md:text-6xl">
            Transform Your Study Materials
            <span className="block text-blue-600">Into Learning Packages</span>
          </h1>
          <p className="mb-8 text-xl text-gray-600 md:text-2xl">
            Convert PDFs, text files, or URLs into comprehensive study packages
            with slides, quizzes, flashcards, and audio explanations powered by
            AI.
          </p>
          <div className="flex flex-col gap-4 sm:flex-row sm:justify-center">
            <Link
              href="/auth"
              className="rounded-lg bg-blue-600 px-8 py-4 text-lg font-semibold text-white transition-colors hover:bg-blue-700"
            >
              Start Learning Now
            </Link>
            <Link
              href="/auth"
              className="rounded-lg border-2 border-blue-600 px-8 py-4 text-lg font-semibold text-blue-600 transition-colors hover:bg-blue-50"
            >
              Learn More
            </Link>
          </div>
        </div>

        {/* Features Grid */}
        <div className="mt-32 grid gap-8 md:grid-cols-3">
          <div className="rounded-xl bg-white p-8 shadow-lg">
            <div className="mb-4 text-4xl">📚</div>
            <h3 className="mb-3 text-xl font-semibold text-gray-900">
              Smart Content Processing
            </h3>
            <p className="text-gray-600">
              Upload PDFs, text files, or URLs. Our AI extracts key topics and
              creates structured learning materials automatically.
            </p>
          </div>

          <div className="rounded-xl bg-white p-8 shadow-lg">
            <div className="mb-4 text-4xl">🎯</div>
            <h3 className="mb-3 text-xl font-semibold text-gray-900">
              Interactive Learning
            </h3>
            <p className="text-gray-600">
              Engage with AI-generated slides, quizzes, and flashcards. Track
              your progress and master concepts at your own pace.
            </p>
          </div>

          <div className="rounded-xl bg-white p-8 shadow-lg">
            <div className="mb-4 text-4xl">🎨</div>
            <h3 className="mb-3 text-xl font-semibold text-gray-900">
              Visual & Audio
            </h3>
            <p className="text-gray-600">
              Learn with AI-generated diagrams and audio explanations. Multiple
              formats help you understand and retain information better.
            </p>
          </div>
        </div>

        {/* How It Works */}
        <div className="mt-32">
          <h2 className="mb-12 text-center text-3xl font-bold text-gray-900">
            How It Works
          </h2>
          <div className="grid gap-8 md:grid-cols-4">
            <div className="text-center">
              <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-blue-100 text-2xl font-bold text-blue-600">
                1
              </div>
              <h4 className="mb-2 font-semibold text-gray-900">Upload</h4>
              <p className="text-sm text-gray-600">
                Upload your PDF, text file, or paste a URL
              </p>
            </div>
            <div className="text-center">
              <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-blue-100 text-2xl font-bold text-blue-600">
                2
              </div>
              <h4 className="mb-2 font-semibold text-gray-900">Process</h4>
              <p className="text-sm text-gray-600">
                AI extracts topics and generates structured content
              </p>
            </div>
            <div className="text-center">
              <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-blue-100 text-2xl font-bold text-blue-600">
                3
              </div>
              <h4 className="mb-2 font-semibold text-gray-900">Generate</h4>
              <p className="text-sm text-gray-600">
                Create slides, quizzes, flashcards, and audio
              </p>
            </div>
            <div className="text-center">
              <div className="mx-auto mb-4 flex h-16 w-16 items-center justify-center rounded-full bg-blue-100 text-2xl font-bold text-blue-600">
                4
              </div>
              <h4 className="mb-2 font-semibold text-gray-900">Learn</h4>
              <p className="text-sm text-gray-600">
                Study with interactive materials and track progress
              </p>
            </div>
          </div>
        </div>

        {/* CTA Section */}
        <div className="mt-32 rounded-2xl bg-gradient-to-r from-blue-600 to-purple-600 p-12 text-center text-white">
          <h2 className="mb-4 text-3xl font-bold">Ready to Transform Your Learning?</h2>
          <p className="mb-8 text-xl opacity-90">
            Join StudyBuddy and turn any material into an interactive study
            experience.
          </p>
          <Link
            href="/auth"
            className="inline-block rounded-lg bg-white px-8 py-4 text-lg font-semibold text-blue-600 transition-colors hover:bg-gray-100"
          >
            Get Started Free
          </Link>
        </div>
      </main>

      {/* Footer */}
      <footer className="mt-20 border-t border-gray-200 bg-white py-8">
        <div className="container mx-auto px-6 text-center text-gray-600">
          <p>&copy; 2025 StudyBuddy. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}
