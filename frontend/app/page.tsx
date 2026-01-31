import Link from "next/link";

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-50 to-white">
      {/* Header */}
      <header className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="h-10 w-10 rounded-lg bg-blue-600 flex items-center justify-center">
              <span className="text-white font-bold text-xl">🎙️</span>
            </div>
            <span className="font-bold text-2xl">Voice Platform</span>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/login">
              <button className="px-4 py-2 text-gray-600 hover:text-gray-900">
                Login
              </button>
            </Link>
            <Link href="/register">
              <button className="px-6 py-2 bg-blue-600 text-white rounded-lg hover:bg-blue-700">
                Sign Up
              </button>
            </Link>
          </div>
        </div>
      </header>

      {/* Hero Section */}
      <main className="container mx-auto px-4 py-20">
        <div className="text-center max-w-4xl mx-auto">
          <h1 className="text-5xl font-bold tracking-tight mb-6">
            Make AI-Powered Voice Calls at Scale
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Create intelligent AI agents that can make thousands of calls, 
            understand conversations, and provide insights automatically.
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link href="/register">
              <button className="px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-lg font-medium">
                Get Started Free
              </button>
            </Link>
            <Link href="/login">
              <button className="px-8 py-3 border border-gray-300 text-gray-700 rounded-lg hover:bg-gray-50 text-lg font-medium">
                View Demo
              </button>
            </Link>
          </div>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-4 gap-8 mt-20">
          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-blue-100 flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">🤖</span>
            </div>
            <h3 className="font-semibold text-lg mb-2">AI Agents</h3>
            <p className="text-gray-600">
              Create intelligent agents that understand and respond naturally
            </p>
          </div>

          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-blue-100 flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">📞</span>
            </div>
            <h3 className="font-semibold text-lg mb-2">Bulk Campaigns</h3>
            <p className="text-gray-600">
              Launch campaigns with thousands of calls simultaneously
            </p>
          </div>

          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-blue-100 flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">📊</span>
            </div>
            <h3 className="font-semibold text-lg mb-2">Real-time Analytics</h3>
            <p className="text-gray-600">
              Track performance, sentiment, and insights in real-time
            </p>
          </div>

          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-blue-100 flex items-center justify-center mx-auto mb-4">
              <span className="text-3xl">💰</span>
            </div>
            <h3 className="font-semibold text-lg mb-2">Cost Optimization</h3>
            <p className="text-gray-600">
              Track spending and optimize costs with intelligent insights
            </p>
          </div>
        </div>

        {/* CTA Section */}
        <div className="mt-20 text-center">
          <div className="bg-blue-50 rounded-2xl p-12">
            <h2 className="text-3xl font-bold mb-4">Ready to get started?</h2>
            <p className="text-lg text-gray-600 mb-6">
              Join thousands of businesses using AI voice calling
            </p>
            <Link href="/register">
              <button className="px-8 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 text-lg font-medium">
                Start Free Trial
              </button>
            </Link>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="container mx-auto px-4 py-8 mt-20 border-t">
        <div className="text-center text-gray-600">
          <p>© 2026 Voice Calling Platform. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}