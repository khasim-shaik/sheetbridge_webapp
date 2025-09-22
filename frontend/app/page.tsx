import Link from 'next/link'
import { ArrowRight, Database, FileSpreadsheet, Zap, Shield, Clock, Users } from 'lucide-react'

export default function Home() {
  return (
    <div className="min-h-screen bg-gradient-to-br from-blue-50 to-indigo-100">
      {/* Navigation */}
      <nav className="bg-white shadow-sm">
        <div className="container mx-auto px-4 sm:px-6 lg:px-8">
          <div className="flex justify-between items-center h-16">
            <div className="flex items-center">
              <Database className="h-8 w-8 text-indigo-600 mr-2" />
              <span className="font-bold text-xl">SheetBridge</span>
            </div>
            <div className="flex space-x-4">
              <Link href="/login" className="text-gray-700 hover:text-indigo-600">
                Login
              </Link>
              <Link
                href="/register"
                className="bg-indigo-600 text-white px-4 py-2 rounded-md hover:bg-indigo-700 transition"
              >
                Get Started
              </Link>
            </div>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="container mx-auto px-4 py-20">
        <div className="text-center max-w-3xl mx-auto">
          <h1 className="text-5xl font-bold text-gray-900 mb-6">
            Connect Google Sheets to Redshift in Minutes
          </h1>
          <p className="text-xl text-gray-600 mb-8">
            Stop copying and pasting. Start syncing. SheetBridge makes it easy to transfer your spreadsheet data to AWS Redshift for powerful analytics.
          </p>
          <div className="flex gap-4 justify-center">
            <Link
              href="/register"
              className="bg-indigo-600 text-white px-6 py-3 rounded-lg hover:bg-indigo-700 transition flex items-center gap-2"
            >
              Start Free Trial
              <ArrowRight className="h-5 w-5" />
            </Link>
            <Link
              href="#how-it-works"
              className="border border-gray-300 text-gray-700 px-6 py-3 rounded-lg hover:bg-gray-50 transition"
            >
              See How It Works
            </Link>
          </div>
        </div>
      </section>

      {/* Features Grid */}
      <section className="container mx-auto px-4 py-20">
        <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
          Why Choose SheetBridge?
        </h2>
        <div className="grid md:grid-cols-3 gap-8">
          <div className="bg-white p-6 rounded-lg shadow-md">
            <FileSpreadsheet className="h-12 w-12 text-indigo-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Easy Sheet Connection</h3>
            <p className="text-gray-600">
              Simply paste your Google Sheets URL or authenticate with Google. No complex setup required.
            </p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <Zap className="h-12 w-12 text-indigo-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Real-Time Sync</h3>
            <p className="text-gray-600">
              Watch your data transfer in real-time with progress tracking and detailed logs.
            </p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <Shield className="h-12 w-12 text-indigo-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Enterprise Security</h3>
            <p className="text-gray-600">
              Your credentials are encrypted and never stored. Support for IAM roles and VPC endpoints.
            </p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <Database className="h-12 w-12 text-indigo-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Smart Type Detection</h3>
            <p className="text-gray-600">
              Automatically detects column types or manually override for perfect schema mapping.
            </p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <Clock className="h-12 w-12 text-indigo-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Scheduled Transfers</h3>
            <p className="text-gray-600">
              Set up recurring transfers to keep your Redshift data always up-to-date.
            </p>
          </div>
          <div className="bg-white p-6 rounded-lg shadow-md">
            <Users className="h-12 w-12 text-indigo-600 mb-4" />
            <h3 className="text-xl font-semibold mb-2">Team Collaboration</h3>
            <p className="text-gray-600">
              Share connections and transfer configurations with your team members.
            </p>
          </div>
        </div>
      </section>

      {/* How It Works */}
      <section id="how-it-works" className="bg-white py-20">
        <div className="container mx-auto px-4">
          <h2 className="text-3xl font-bold text-center text-gray-900 mb-12">
            How It Works
          </h2>
          <div className="max-w-4xl mx-auto">
            <div className="space-y-8">
              <div className="flex items-start gap-4">
                <div className="bg-indigo-600 text-white rounded-full w-10 h-10 flex items-center justify-center flex-shrink-0">
                  1
                </div>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Connect Your Sheet</h3>
                  <p className="text-gray-600">
                    Paste your Google Sheets URL or authenticate with Google to access your spreadsheets.
                  </p>
                </div>
              </div>
              <div className="flex items-start gap-4">
                <div className="bg-indigo-600 text-white rounded-full w-10 h-10 flex items-center justify-center flex-shrink-0">
                  2
                </div>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Configure Redshift</h3>
                  <p className="text-gray-600">
                    Enter your Redshift connection details. We support both Redshift Classic and Serverless.
                  </p>
                </div>
              </div>
              <div className="flex items-start gap-4">
                <div className="bg-indigo-600 text-white rounded-full w-10 h-10 flex items-center justify-center flex-shrink-0">
                  3
                </div>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Map Your Columns</h3>
                  <p className="text-gray-600">
                    Review auto-detected column types and mappings. Adjust as needed for your schema.
                  </p>
                </div>
              </div>
              <div className="flex items-start gap-4">
                <div className="bg-indigo-600 text-white rounded-full w-10 h-10 flex items-center justify-center flex-shrink-0">
                  4
                </div>
                <div>
                  <h3 className="text-xl font-semibold mb-2">Transfer & Monitor</h3>
                  <p className="text-gray-600">
                    Click transfer and watch your data flow into Redshift with real-time progress updates.
                  </p>
                </div>
              </div>
            </div>
          </div>
        </div>
      </section>

      {/* CTA Section */}
      <section className="container mx-auto px-4 py-20">
        <div className="bg-indigo-600 rounded-2xl p-12 text-center text-white">
          <h2 className="text-3xl font-bold mb-4">
            Ready to Bridge Your Data Gap?
          </h2>
          <p className="text-xl mb-8 opacity-90">
            Start your free trial today. No credit card required.
          </p>
          <Link
            href="/register"
            className="bg-white text-indigo-600 px-8 py-3 rounded-lg hover:bg-gray-100 transition inline-flex items-center gap-2 font-semibold"
          >
            Get Started Free
            <ArrowRight className="h-5 w-5" />
          </Link>
        </div>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-white py-12">
        <div className="container mx-auto px-4">
          <div className="flex flex-col md:flex-row justify-between items-center">
            <div className="flex items-center mb-4 md:mb-0">
              <Database className="h-6 w-6 mr-2" />
              <span className="font-bold">SheetBridge</span>
            </div>
            <div className="flex space-x-6">
              <Link href="/privacy" className="hover:text-indigo-400 transition">
                Privacy
              </Link>
              <Link href="/terms" className="hover:text-indigo-400 transition">
                Terms
              </Link>
              <Link href="/docs" className="hover:text-indigo-400 transition">
                Documentation
              </Link>
              <Link href="/support" className="hover:text-indigo-400 transition">
                Support
              </Link>
            </div>
          </div>
          <div className="mt-8 text-center text-gray-400">
            © 2024 SheetBridge. All rights reserved.
          </div>
        </div>
      </footer>
    </div>
  );
}
