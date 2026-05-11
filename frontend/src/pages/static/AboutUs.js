import React from "react";

const AboutUs = () => {
  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <header className="mb-10">
          <h1 className="text-4xl md:text-5xl font-heading font-bold text-gray-900 mb-4">
            About Tradeict Network
          </h1>
          <p className="text-lg text-gray-600">
            Tradeict Network is a mobile-first fintech platform that helps users
            participate in plan-based investing, automated arbitrage strategies,
            and referral-driven rewards using a structured wallet system and
            strict KYC.
          </p>
        </header>

        {/* Mission */}
        <section className="mb-10">
          <h2 className="text-2xl font-semibold text-gray-900 mb-3">
            Our Mission
          </h2>
          <p className="text-gray-700 leading-relaxed">
            Our goal is simple: make crypto participation more disciplined,
            transparent, and process-driven. Instead of emotional, manual
            trading, Tradeict Network focuses on rule-based strategies,
            scheduled payouts, and audit-friendly records so that users always
            know what is happening with their funds.
          </p>
        </section>

        {/* What we offer */}
        <section className="mb-10">
          <h2 className="text-2xl font-semibold text-gray-900 mb-3">
            What We Offer
          </h2>
          <div className="grid md:grid-cols-2 gap-6">
            <div className="border border-gray-200 rounded-xl p-5">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Plan-Based Investing
              </h3>
              <p className="text-gray-700 text-sm leading-relaxed">
                Users can choose from structured plans (like Prime and Premium)
                with defined minimum investment amounts, lock-in periods, and
                scheduled withdrawal rules. Payouts are handled centrally and
                reflected in wallet balances and transaction history.
              </p>
            </div>
            <div className="border border-gray-200 rounded-xl p-5">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Automated Arbitrage Engine
              </h3>
              <p className="text-gray-700 text-sm leading-relaxed">
                The backend continuously monitors arbitrage opportunities across
                markets, stores trades and opportunities, and exposes them
                through APIs and JSON feeds that power the trading dashboards.
                The aim is to systematize opportunity discovery, not to promise
                guaranteed profits.
              </p>
            </div>
            <div className="border border-gray-200 rounded-xl p-5">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Wallet & Payout Infrastructure
              </h3>
              <p className="text-gray-700 text-sm leading-relaxed">
                Each user has a structured wallet with balances for capital,
                trading profits, and network/MLM rewards. Deposits, withdrawals,
                and internal transfers are logged as transactions, with admin
                review flows for critical operations.
              </p>
            </div>
            <div className="border border-gray-200 rounded-xl p-5">
              <h3 className="text-lg font-semibold text-gray-900 mb-2">
                Referral & Rewards Layer
              </h3>
              <p className="text-gray-700 text-sm leading-relaxed">
                A multi-level referral engine tracks network growth and
                commissions. Milestones can unlock additional rewards like
                bonuses and lifestyle incentives, subject to platform policies.
              </p>
            </div>
          </div>
        </section>

        {/* How the system is built */}
        <section className="mb-10">
          <h2 className="text-2xl font-semibold text-gray-900 mb-3">
            How the Platform Is Built
          </h2>
          <p className="text-gray-700 leading-relaxed mb-3">
            Tradeict Network is powered by an async FastAPI backend and a
            modern React frontend. The backend manages authentication, wallets,
            referrals, KYC, deposits, withdrawals, arbitrage ingestion, and
            admin tooling. The frontend provides a unified experience across
            mobile and admin panels, with JWT-based sessions and responsive
            layouts.
          </p>
          <p className="text-gray-700 leading-relaxed">
            Every financial action—deposits, profit posting, commissions,
            withdrawals—is recorded in the database and can be audited via
            dedicated admin dashboards and log streams.
          </p>
        </section>

        {/* Risk stance */}
        <section className="mb-10">
          <h2 className="text-2xl font-semibold text-gray-900 mb-3">
            Our View on Risk
          </h2>
          <p className="text-gray-700 leading-relaxed">
            Crypto assets and arbitrage strategies always carry risk. Market
            conditions, liquidity, exchange reliability, and operational
            dependencies can all affect results. Tradeict Network does{" "}
            <span className="font-semibold">not</span> guarantee profits or
            capital protection. Any plan percentages or illustrations shown in
            the app are examples only and can change without notice.
          </p>
        </section>

        {/* Commitment */}
        <section>
          <h2 className="text-2xl font-semibold text-gray-900 mb-3">
            Our Commitment
          </h2>
          <p className="text-gray-700 leading-relaxed">
            We are committed to keeping the platform transparent, auditable, and
            policy-driven. That means clear KYC requirements, structured plan
            rules, explicit withdrawal policies, and documented admin actions.
            As the regulatory landscape evolves, our product and policies may
            change to remain aligned with applicable laws and best practices.
          </p>
        </section>
      </div>
    </div>
  );
};

export default AboutUs;
