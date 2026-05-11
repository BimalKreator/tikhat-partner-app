import React from 'react';
import { useNavigate } from 'react-router-dom';
import {
  ArrowRight,
  Shield,
  TrendingUp,
  Users,
  Award,
  Zap,
  Lock,
  Headphones,
  CheckCircle,
  BarChart3,
  Globe
} from 'lucide-react';

const LandingPage = () => {
  const navigate = useNavigate();

  return (
    <div className="min-h-screen bg-white">

      {/* Navigation */}
      <nav className="bg-white border-b border-gray-200 sticky top-0 z-50">
        <div className="max-w-7xl mx-auto px-4 flex justify-between items-center h-16">
          <img src="/logo.png" alt="Tikhat Partner" className="h-12 object-contain" />
          <div className="flex gap-4">
            <button onClick={() => navigate('/login')} className="text-gray-700 font-semibold">
              Login
            </button>
            <button onClick={() => navigate('/register')} className="bg-primary text-white font-semibold px-6 py-2 rounded-lg">
              Become a Partner
            </button>
          </div>
        </div>
      </nav>

      {/* Hero Section */}
      <section className="bg-gradient-to-br from-primary to-blue-900 text-white py-20">
        <div className="max-w-5xl mx-auto text-center px-4">
          <h1 className="text-5xl font-bold mb-6">
            Tikhat Foods Partner App
          </h1>
          <p className="text-2xl mb-4 text-blue-100">
            Participate in Food Production. Grow With Demand.
          </p>
          <p className="text-lg text-blue-50 mb-8">
            Tikhat Foods enables partners to participate in real-world food production,
            distribution, and sales operations through a transparent partner model.
            Track production cycles, sales performance, and profit settlements — all in one place.
          </p>
          <button
            onClick={() => navigate('/register')}
            className="bg-white text-primary font-bold px-8 py-4 rounded-lg flex items-center gap-2 mx-auto"
          >
            Start as a Partner <ArrowRight />
          </button>
        </div>
      </section>

      {/* How It Works */}
      <section className="py-20 bg-gray-50">
        <div className="max-w-6xl mx-auto px-4">
          <div className="text-center mb-12">
            <h2 className="text-4xl font-bold mb-4">How the Partner Model Works</h2>
            <p className="text-xl text-gray-700">
              Simple. Transparent. Based on real production and sales.
            </p>
          </div>

          <div className="grid md:grid-cols-3 gap-8">
            <div className="bg-white p-8 rounded-2xl shadow text-center">
              <TrendingUp className="w-12 h-12 text-primary mx-auto mb-4" />
              <h3 className="text-xl font-semibold mb-2">1. Start Production Cycle</h3>
              <p className="text-gray-600">
                Allocate capital towards food production and operational activities.
              </p>
            </div>

            <div className="bg-white p-8 rounded-2xl shadow text-center">
              <BarChart3 className="w-12 h-12 text-success mx-auto mb-4" />
              <h3 className="text-xl font-semibold mb-2">2. Track Sales Performance</h3>
              <p className="text-gray-600">
                Monitor production output, distribution, and market demand in real time.
              </p>
            </div>

            <div className="bg-white p-8 rounded-2xl shadow text-center">
              <Award className="w-12 h-12 text-warning mx-auto mb-4" />
              <h3 className="text-xl font-semibold mb-2">3. Receive Profit Settlement</h3>
              <p className="text-gray-600">
                Profits are shared based on completed production cycles and sales results.
              </p>
            </div>
          </div>
        </div>
      </section>

      {/* Why Choose Tikhat */}
      <section className="py-20">
        <div className="max-w-6xl mx-auto px-4">
          <h2 className="text-4xl font-bold text-center mb-12">
            Why Partner With Tikhat Foods
          </h2>

          <div className="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {[
              { icon: Shield, title: 'Real Business Model', desc: 'Food production and distribution backed by real demand' },
              { icon: Users, title: 'Growing Partner Network', desc: 'Expand through referrals and regional partners' },
              { icon: Zap, title: 'Efficient Operations', desc: 'Streamlined production cycles and logistics' },
              { icon: CheckCircle, title: 'Transparent Records', desc: 'Clear reporting for production, sales, and profits' },
              { icon: Lock, title: 'Compliance Focused', desc: 'KYC-based partner onboarding and audits' },
              { icon: Headphones, title: 'Dedicated Support', desc: 'Partner assistance and operational guidance' },
            ].map((item, i) => {
              const Icon = item.icon;
              return (
                <div key={i} className="border rounded-xl p-6 hover:shadow-lg transition">
                  <Icon className="w-8 h-8 text-primary mb-3" />
                  <h3 className="font-semibold text-lg mb-1">{item.title}</h3>
                  <p className="text-gray-600">{item.desc}</p>
                </div>
              );
            })}
          </div>
        </div>
      </section>

      {/* Security */}
      <section className="py-20 bg-gray-900 text-white">
        <div className="max-w-6xl mx-auto px-4 text-center">
          <h2 className="text-4xl font-bold mb-12">Built on Trust & Transparency</h2>
          <div className="grid md:grid-cols-4 gap-8">
            {[
              'Verified Partners',
              'Secure Records',
              'Operational Audits',
              'Clear Profit Settlement'
            ].map((text, i) => (
              <div key={i}>
                <Shield className="w-10 h-10 text-primary mx-auto mb-3" />
                <p className="font-semibold">{text}</p>
              </div>
            ))}
          </div>
        </div>
      </section>

      {/* CTA */}
      <section className="py-20 bg-primary text-white text-center">
        <h2 className="text-4xl font-bold mb-4">
          Become a Tikhat Foods Partner
        </h2>
        <p className="text-xl mb-8 opacity-90">
          Join a growing food production ecosystem and scale with real demand.
        </p>
        <button
          onClick={() => navigate('/register')}
          className="bg-white text-primary font-bold px-10 py-4 rounded-lg"
        >
          Join Now
        </button>
      </section>

      {/* Footer */}
      <footer className="bg-gray-900 text-gray-400 py-10">
        <div className="max-w-6xl mx-auto px-4 text-center">
          <img src="/logo.png" alt="Tikhat Partner" className="h-10 mx-auto mb-4" />
          <p className="text-sm">
            © 2025 Tikhat Foods. All Rights Reserved.
          </p>
        </div>
      </footer>
    </div>
  );
};

export default LandingPage;
