import Link from "next/link";
import { Button } from "@/components/ui/button";
import { Bot, Phone, BarChart3, DollarSign } from "lucide-react";

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-gray-50 to-white">
      {/* Header */}
      <header className="container mx-auto px-4 py-6">
        <div className="flex items-center justify-between">
          <div className="flex items-center gap-2">
            <div className="h-10 w-10 rounded-lg bg-primary flex items-center justify-center">
              <span className="text-primary-foreground font-bold text-xl">🎙️</span>
            </div>
            <span className="font-bold text-2xl">Voice Platform</span>
          </div>
          <div className="flex items-center gap-4">
            <Link href="/login">
              <Button variant="ghost">Login</Button>
            </Link>
            <Link href="/register">
              <Button>Sign Up</Button>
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
          <p className="text-xl text-muted-foreground mb-8">
            Create intelligent AI agents that can make thousands of calls, 
            understand conversations, and provide insights automatically.
          </p>
          <div className="flex items-center justify-center gap-4">
            <Link href="/register">
              <Button size="lg" className="text-lg px-8">
                Get Started Free
              </Button>
            </Link>
            <Link href="/login">
              <Button size="lg" variant="outline" className="text-lg px-8">
                View Demo
              </Button>
            </Link>
          </div>
        </div>

        {/* Features */}
        <div className="grid md:grid-cols-4 gap-8 mt-20">
          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-4">
              <Bot className="h-8 w-8 text-primary" />
            </div>
            <h3 className="font-semibold text-lg mb-2">AI Agents</h3>
            <p className="text-muted-foreground">
              Create intelligent agents that understand and respond naturally
            </p>
          </div>

          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-4">
              <Phone className="h-8 w-8 text-primary" />
            </div>
            <h3 className="font-semibold text-lg mb-2">Bulk Campaigns</h3>
            <p className="text-muted-foreground">
              Launch campaigns with thousands of calls simultaneously
            </p>
          </div>

          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-4">
              <BarChart3 className="h-8 w-8 text-primary" />
            </div>
            <h3 className="font-semibold text-lg mb-2">Real-time Analytics</h3>
            <p className="text-muted-foreground">
              Track performance, sentiment, and insights in real-time
            </p>
          </div>

          <div className="text-center p-6">
            <div className="h-16 w-16 rounded-full bg-primary/10 flex items-center justify-center mx-auto mb-4">
              <DollarSign className="h-8 w-8 text-primary" />
            </div>
            <h3 className="font-semibold text-lg mb-2">Cost Optimization</h3>
            <p className="text-muted-foreground">
              Track spending and optimize costs with intelligent insights
            </p>
          </div>
        </div>

        {/* CTA */}
        <div className="mt-20 text-center">
          <div className="bg-primary/5 rounded-2xl p-12">
            <h2 className="text-3xl font-bold mb-4">Ready to get started?</h2>
            <p className="text-lg text-muted-foreground mb-6">
              Join thousands of businesses using AI voice calling
            </p>
            <Link href="/register">
              <Button size="lg" className="text-lg px-8">
                Start Free Trial
              </Button>
            </Link>
          </div>
        </div>
      </main>

      {/* Footer */}
      <footer className="container mx-auto px-4 py-8 mt-20 border-t">
        <div className="text-center text-muted-foreground">
          <p>© 2026 Voice Calling Platform. All rights reserved.</p>
        </div>
      </footer>
    </div>
  );
}