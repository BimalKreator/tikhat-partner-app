import React from "react";

const scrollToId = (id) => {
  const el = document.getElementById(id);
  if (el) el.scrollIntoView({ behavior: "smooth", block: "start" });
};

function Nav() {
  const [open, setOpen] = React.useState(false);

  React.useEffect(() => {
    const onResize = () => {
      if (window.innerWidth > 960) setOpen(false);
    };
    window.addEventListener("resize", onResize);
    return () => window.removeEventListener("resize", onResize);
  }, []);

  const handle = (id) => (e) => {
    e.preventDefault();
    setOpen(false);
    scrollToId(id);
  };

  return (
    <nav className="sticky top-0 z-50 border-b border-slate-200 bg-white/90 backdrop-blur">
      <div className="mx-auto flex max-w-7xl items-center justify-between px-3 py-3 sm:px-4 md:px-6 lg:px-8">
        <a
          href="#home"
          onClick={(e) => {
            e.preventDefault();
            scrollToId("home");
          }}
          aria-label="Tradeict Network Home"
          className="flex items-center gap-2"
        >
          <img
            src="https://customer-assets.emergentagent.com/job_tradeict-network-2/artifacts/d422huf2_TAI%20Network%20Blue.png"
            alt="Tradeict Network"
            className="h-8 sm:h-10 md:h-11 w-auto object-contain"
            onError={(e) => {
              e.currentTarget.style.display = "none";
            }}
          />
        </a>

        {/* Desktop links */}
        <div className="hidden items-center gap-6 text-sm font-medium text-slate-700 md:flex">
          <button
            onClick={handle("services")}
            className="hover:text-blue-600"
          >
            Plans & Features
          </button>
          <button onClick={handle("why")} className="hover:text-blue-600">
            Why Tradeict
          </button>
          <button onClick={handle("about")} className="hover:text-blue-600">
            About
          </button>
          <button onClick={handle("contact")} className="hover:text-blue-600">
            Contact
          </button>
        </div>

        {/* Mobile menu button */}
        <button
          className="inline-flex items-center justify-center rounded-md border border-slate-300 bg-white px-2 py-1 text-slate-700 md:hidden"
          aria-label="Toggle menu"
          onClick={() => setOpen(!open)}
        >
          <svg
            width="22"
            height="22"
            viewBox="0 0 24 24"
            fill="none"
            xmlns="http://www.w3.org/2000/svg"
          >
            <path
              d="M4 7H20"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
            />
            <path
              d="M4 12H20"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
            />
            <path
              d="M4 17H20"
              stroke="currentColor"
              strokeWidth="2"
              strokeLinecap="round"
            />
          </svg>
        </button>
      </div>

      {/* Mobile menu */}
      {open && (
        <div className="mx-auto flex max-w-7xl flex-col space-y-1 px-3 pb-3 text-sm text-slate-700 sm:px-4 md:px-6 lg:px-8 md:hidden">
          <button
            onClick={handle("services")}
            className="w-full rounded-md px-2 py-2 text-left hover:bg-slate-100"
          >
            Plans & Features
          </button>
          <button
            onClick={handle("why")}
            className="w-full rounded-md px-2 py-2 text-left hover:bg-slate-100"
          >
            Why Tradeict
          </button>
          <button
            onClick={handle("about")}
            className="w-full rounded-md px-2 py-2 text-left hover:bg-slate-100"
          >
            About
          </button>
          <button
            onClick={handle("contact")}
            className="w-full rounded-md px-2 py-2 text-left hover:bg-slate-100"
          >
            Contact
          </button>
        </div>
      )}
    </nav>
  );
}

function Hero() {
  return (
    <header
      id="home"
      className="bg-gradient-to-br from-slate-900 via-slate-800 to-blue-900 py-16 sm:py-20 md:py-24"
    >
      <div className="mx-auto flex max-w-7xl flex-col gap-10 px-3 sm:px-4 md:grid md:grid-cols-[minmax(0,1.4fr)_minmax(0,1fr)] md:px-6 lg:px-8 md:items-center">
        <div>
          <h1 className="text-3xl sm:text-4xl md:text-5xl font-bold tracking-tight text-white">
            Tradeict Network — The Smarter Way to Approach Crypto Trading.
          </h1>
          <p className="mt-4 max-w-xl text-sm sm:text-base md:text-lg text-slate-100">
            Tradeict Network is a rules-based crypto platform focused on
            arbitrage, structured plans, and policy-driven withdrawals. No hype,
            no “guaranteed returns” — just a more disciplined way to participate
            in volatile markets.
          </p>
          <div className="mt-6 flex flex-wrap gap-3">
            <a
              href="#services"
              onClick={(e) => {
                e.preventDefault();
                scrollToId("services");
              }}
              className="inline-flex items-center justify-center rounded-full bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-lg shadow-blue-900/40 hover:bg-blue-500"
            >
              View Plans & Features
            </a>
            <a
              href="#why"
              onClick={(e) => {
                e.preventDefault();
                scrollToId("why");
              }}
              className="inline-flex items-center justify-center rounded-full border border-slate-300 px-4 py-2.5 text-sm font-medium text-slate-100 hover:bg-slate-800/60"
            >
              Why Users Choose Tradeict
            </a>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-700 bg-slate-900/70 p-4 shadow-2xl shadow-black/60">
          <div className="flex aspect-[4/3] w-full items-center justify-center rounded-xl border border-slate-700/60 bg-gradient-to-br from-blue-500/30 via-blue-400/10 to-slate-900 px-4 text-center">
            <div className="space-y-2">
              <div className="text-xs uppercase tracking-wide text-slate-200/80">
                Rules-based crypto framework
              </div>
              <div className="text-xl sm:text-2xl font-semibold text-white">
                Arbitrage, Wallets & Structured Withdrawals
              </div>
              <div className="text-xs sm:text-sm text-slate-200/80">
                KYC-gated access, tracked plans, and policy-driven flows. Market
                dependent, never guaranteed.
              </div>
            </div>
          </div>
        </div>
      </div>
    </header>
  );
}

function Expertise() {
  return (
    <section className="py-12 sm:py-16 md:py-20 bg-white" id="expertise">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          Our Framework
        </h2>
        <p className="mt-3 max-w-3xl text-sm sm:text-base text-slate-600">
          Tradeict Network is built around structured crypto participation:
          arbitrage-led strategies, fixed rules for deposits and withdrawals,
          and clear visibility into capital, profits, and network rewards.
        </p>
        <div className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-3">
          <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-base sm:text-lg font-semibold text-slate-900">
              Arbitrage-First Approach
            </h3>
            <p className="mt-2 text-sm text-slate-600">
              Focused on capturing price differences between exchanges instead
              of gambling on market direction.
            </p>
          </article>
          <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-base sm:text-lg font-semibold text-slate-900">
              Structured Plans
            </h3>
            <p className="mt-2 text-sm text-slate-600">
              Prime and Premium style plans with defined minimums, lock-in
              periods, and policy-driven withdrawals.
            </p>
          </article>
          <article className="rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
            <h3 className="text-base sm:text-lg font-semibold text-slate-900">
              Network & Rewards
            </h3>
            <p className="mt-2 text-sm text-slate-600">
              Referral incentives and milestone-based rewards layered on top of
              plan performance — always rules-based, never random.
            </p>
          </article>
        </div>
      </div>
    </section>
  );
}

function Stats() {
  const stats = [
    { k: "2", v: "Core Plan Types" },
    { k: "3", v: "Ways to Earn" },
    { k: "40d", v: "Typical Lock-In Period" },
    { k: "24/7", v: "System Monitoring" },
  ];
  return (
    <section className="py-10 sm:py-12 bg-slate-50" id="stats">
      <div className="mx-auto grid max-w-7xl grid-cols-2 gap-4 px-3 sm:grid-cols-4 sm:px-4 md:px-6 lg:px-8">
        {stats.map((s) => (
          <div
            key={s.v}
            className="rounded-2xl border border-slate-200 bg-white p-4 text-center shadow-sm"
          >
            <div className="text-2xl sm:text-3xl font-extrabold text-slate-900">
              {s.k}
            </div>
            <div className="mt-1 text-xs sm:text-sm text-slate-600">{s.v}</div>
          </div>
        ))}
      </div>
    </section>
  );
}

function Clients() {
  const logos = [
    "Prime Members",
    "Premium Members",
    "Network Leaders",
    "Arb Traders",
    "Long-Term Users",
    "Early Adopters",
  ];
  return (
    <section className="py-12 sm:py-16 md:py-20 bg-white" id="clients">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          Built for serious crypto participants
        </h2>
        <p className="mt-2 text-sm sm:text-base text-slate-600 max-w-2xl">
          Tradeict Network is designed for users who want structure and rules —
          not blind speculation.
        </p>
        <div className="mt-6 grid grid-cols-2 gap-3 sm:grid-cols-3 md:grid-cols-6">
          {logos.map((l) => (
            <div
              key={l}
              className="flex items-center justify-center rounded-xl border border-slate-200 bg-slate-50 px-3 py-4 text-xs sm:text-sm font-medium text-slate-600 text-center"
            >
              {l}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function Testimonials() {
  const items = [
    {
      n: "R. Mehta",
      r: "Prime Plan User",
      q: "The biggest difference with Tradeict is discipline. I see my capital, profits, and withdrawals clearly instead of random trades.",
    },
    {
      n: "S. Khan",
      r: "Network Leader",
      q: "Referral logic is transparent and rule-based. No confusion about who earns what and when.",
    },
    {
      n: "A. Verma",
      r: "Premium Plan User",
      q: "I like that they openly say returns are not guaranteed. The focus on process and policy feels much more real.",
    },
  ];
  return (
    <section className="py-12 sm:py-16 md:py-20 bg-slate-50" id="testimonials">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          What users say
        </h2>
        <div className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-3">
          {items.map((t) => (
            <div
              key={t.n}
              className="flex h-full flex-col rounded-2xl border border-slate-200 bg-white p-5 shadow-sm"
            >
              <p className="text-sm sm:text-base text-slate-800">
                “{t.q}”
              </p>
              <div className="mt-4 text-xs sm:text-sm text-slate-500">
                {t.n} • {t.r}
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function FAQ() {
  const items = [
    {
      q: "Are returns guaranteed?",
      a: "No. All ranges shown (like 2–4% or 6–8% monthly) are indicative, model-based, and depend entirely on market conditions and execution. Nothing is fixed or promised.",
    },
    {
      q: "What is the basic structure of a plan?",
      a: "Each plan has a minimum contribution, a lock-in period, rules for profit withdrawals, and separate rules for capital withdrawals — all enforced via policy.",
    },
    {
      q: "How do withdrawals work?",
      a: "Withdrawals are requested via the app, checked against plan rules and wallet balances, then processed according to internal timelines and compliance checks.",
    },
  ];
  const [open, setOpen] = React.useState(0);

  return (
    <section className="py-12 sm:py-16 md:py-20 bg-white" id="faq">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          Frequently Asked Questions
        </h2>
        <div className="mt-6 space-y-4">
          {items.map((it, idx) => (
            <div
              key={it.q}
              className="rounded-2xl border border-slate-200 bg-slate-50 p-4 sm:p-5"
            >
              <button
                onClick={() => setOpen(open === idx ? -1 : idx)}
                className="flex w-full items-center justify-between text-left text-sm sm:text-base font-semibold text-slate-900"
              >
                <span>{it.q}</span>
                <span className="text-slate-400">
                  {open === idx ? "−" : "+"}
                </span>
              </button>
              {open === idx && (
                <p className="mt-2 text-sm text-slate-600">{it.a}</p>
              )}
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function WhyChoose() {
  const items = [
    {
      t: "Rules Over Hype",
      d: "Clear policies, defined limits, and documented flows instead of emotional trading and random promises.",
    },
    {
      t: "Transparent Structure",
      d: "Separate views for capital, profits, and network earnings so you always know what you’re looking at.",
    },
    {
      t: "KYC & Compliance Focused",
      d: "Core actions are gated behind KYC and internal checks to reduce misuse and maintain traceability.",
    },
    {
      t: "Aligned Incentives",
      d: "Referral and rewards logic is tied to real participation and performance, not just blind recruiting.",
    },
  ];
  return (
    <section className="py-12 sm:py-16 md:py-20 bg-slate-50" id="why">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          Why Choose Tradeict Network?
        </h2>
        <div className="mt-6 space-y-4">
          {items.map((it) => (
            <div
              key={it.t}
              className="flex gap-3 rounded-2xl border border-slate-200 bg-white p-4 sm:p-5"
            >
              <div className="mt-1 h-2.5 w-2.5 flex-shrink-0 rounded-full bg-blue-500" />
              <div>
                <div className="text-sm sm:text-base font-semibold text-slate-900">
                  {it.t}
                </div>
                <div className="mt-1 text-sm text-slate-600">{it.d}</div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </section>
  );
}

function Services() {
  const services = [
    {
      title: "Arbitrage Plans",
      body: "Participate in plans designed to capture exchange price differences with predefined rules and risk parameters.",
    },
    {
      title: "Prime & Premium Tiers",
      body: "Different minimums, lock-in periods, and withdrawal rules to match your risk appetite and capital size.",
    },
    {
      title: "Referral & Network Earnings",
      body: "Structured referral logic with clear slabs, performance-based benefits, and transparent payout calculations.",
    },
    {
      title: "Wallets & Withdrawals",
      body: "Separate balances for capital, earnings, and network rewards, with policy-driven withdrawal eligibility.",
    },
    {
      title: "Analytics & Dashboards",
      body: "High-level views of opportunities, plan performance, and network growth to help you stay informed.",
    },
    {
      title: "KYC & Security Layer",
      body: "KYC-only access for core actions, logging across key events, and processes designed with auditability in mind.",
    },
  ];
  return (
    <section className="py-12 sm:py-16 md:py-20 bg-white" id="services">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          Plans & Features
        </h2>
        <p className="mt-2 max-w-3xl text-sm sm:text-base text-slate-600">
          Tradeict Network combines arbitrage, structured plans, and network
          incentives into a single, rules-driven ecosystem.
        </p>
        <div className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-2 lg:grid-cols-3">
          {services.map((s) => (
            <article
              key={s.title}
              className="h-full rounded-2xl border border-slate-200 bg-slate-50 p-5 shadow-sm"
            >
              <h3 className="text-base sm:text-lg font-semibold text-slate-900">
                {s.title}
              </h3>
              <p className="mt-2 text-sm text-slate-600">{s.body}</p>
            </article>
          ))}
        </div>
      </div>
    </section>
  );
}

function About() {
  return (
    <section className="py-12 sm:py-16 md:py-20 bg-slate-50" id="about">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          About Tradeict Network
        </h2>
        <p className="mt-3 max-w-3xl text-sm sm:text-base text-slate-600">
          Tradeict Network is a rules-based crypto platform built to reduce
          emotional trading and replace it with structure. The ecosystem brings
          together arbitrage-led strategies, plan-based participation, wallet
          segregation, and network rewards — all governed by clear policies and
          processes. It&apos;s not a shortcut to guaranteed profit, but a more
          disciplined way to be in the market.
        </p>
      </div>
    </section>
  );
}

function Contact() {
  return (
    <section className="py-12 sm:py-16 md:py-20 bg-white" id="contact">
      <div className="mx-auto max-w-7xl px-3 sm:px-4 md:px-6 lg:px-8">
        <h2 className="text-2xl sm:text-3xl font-bold text-slate-900">
          Contact Us
        </h2>
        <p className="mt-2 max-w-2xl text-sm sm:text-base text-slate-600">
          For onboarding, plan details, or partnership queries, reach out to our
          team.
        </p>
        <div className="mt-6 grid grid-cols-1 gap-5 sm:grid-cols-3">
          <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5">
            <h3 className="text-sm sm:text-base font-semibold text-slate-900">
              Email
            </h3>
            <p className="mt-2 text-sm text-slate-700">
              <a
                href="mailto:support@tradeict.network"
                className="hover:text-blue-600"
              >
                support@tradeict.network
              </a>
            </p>
            <p className="mt-1 text-sm text-slate-700">
              <a
                href="mailto:info@tradeict.network"
                className="hover:text-blue-600"
              >
                info@tradeict.network
              </a>
            </p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5">
            <h3 className="text-sm sm:text-base font-semibold text-slate-900">
              Support
            </h3>
            <p className="mt-2 text-sm text-slate-700">
              In-app support & ticketing are available once you&apos;re logged
              in to the platform.
            </p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-slate-50 p-5">
            <h3 className="text-sm sm:text-base font-semibold text-slate-900">
              Platform Access
            </h3>
            <p className="mt-2 text-sm text-slate-700">
              Access to live plans and withdrawals is available only to
              KYC-verified users, as per policy.
            </p>
          </div>
        </div>
        <div className="mt-6">
          <a
            className="inline-flex items-center justify-center rounded-full bg-blue-600 px-5 py-2.5 text-sm font-semibold text-white shadow-md hover:bg-blue-500"
            href="mailto:support@tradeict.network?subject=Tradeict%20Network%20Enquiry"
          >
            Email the Tradeict Team
          </a>
        </div>
      </div>
    </section>
  );
}

export default function App() {
  return (
    <div className="min-h-screen bg-white text-slate-900" id="home">
      <Nav />
      <Hero />
      <Expertise />
      <Stats />
      <Clients />
      <Testimonials />
      <FAQ />
      <WhyChoose />
      <Services />
      <About />
      <Contact />
      <footer className="border-t border-slate-200 bg-slate-50 py-6 sm:py-8">
        <div className="mx-auto flex max-w-7xl flex-col gap-4 px-3 sm:px-4 md:px-6 lg:px-8">
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-1 text-base font-semibold text-slate-900">
              <span>Tradeict</span>
              <span className="text-blue-600">Network</span>
            </div>
            <div className="flex flex-wrap gap-4 text-xs sm:text-sm text-slate-600">
              <button
                onClick={(e) => {
                  e.preventDefault();
                  scrollToId("services");
                }}
                className="hover:text-blue-600"
              >
                Plans & Features
              </button>
              <button
                onClick={(e) => {
                  e.preventDefault();
                  scrollToId("about");
                }}
                className="hover:text-blue-600"
              >
                About
              </button>
              <button
                onClick={(e) => {
                  e.preventDefault();
                  scrollToId("contact");
                }}
                className="hover:text-blue-600"
              >
                Contact
              </button>
            </div>
          </div>
          <div className="flex flex-wrap items-center justify-between gap-3 text-xs sm:text-sm text-slate-500">
            <small>
              © {new Date().getFullYear()} Tradeict Network. All rights
              reserved.
            </small>
            <small>Built on a rules-based arbitrage framework</small>
          </div>
        </div>
      </footer>
    </div>
  );
}
