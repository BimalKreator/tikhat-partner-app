import React from "react";

const TermsAndConditions = () => {
  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <header className="mb-8">
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-gray-900 mb-3">
            Terms &amp; Conditions
          </h1>
          <p className="text-sm text-gray-500">
            Last updated: {/* update this when you change content */}{" "}
            27 November 2025
          </p>
        </header>

        <p className="text-sm text-gray-600 mb-6">
          These Terms &amp; Conditions (&quot;Terms&quot;) govern your access
          to and use of the Tradeict Network platform, including our web and
          mobile experiences, dashboards, and services (collectively, the
          &quot;Platform&quot;). By registering an account or using the
          Platform, you agree to be bound by these Terms.
        </p>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            1. Eligibility &amp; Account Registration
          </h2>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>You must be legally eligible to enter into a binding contract.</li>
            <li>
              You agree to provide accurate, complete, and up-to-date
              information during registration and KYC verification.
            </li>
            <li>
              You are responsible for maintaining the confidentiality of your
              login credentials and for all activity under your account.
            </li>
          </ul>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            2. KYC, Compliance &amp; Verification
          </h2>
          <p className="text-gray-700 text-sm mb-2">
            Access to certain features (including deposits, plan activation, and
            withdrawals) may require successful completion of KYC
            (Know-Your-Customer) checks. We may:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>Request identity and address documents.</li>
            <li>
              Use third-party service providers for verification and risk checks.
            </li>
            <li>
              Decline, suspend, or terminate accounts if KYC is incomplete,
              inconsistent, or if we believe there is a compliance risk.
            </li>
          </ul>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            3. Plans, Returns &amp; Wallets
          </h2>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>
              The Platform may offer different investment plans (for example,
              Prime and Premium) with specified minimum amounts, indicative
              return ranges, and lock-in rules.
            </li>
            <li>
              Any percentages, projections, or plan illustrations shown in the
              app are{" "}
              <span className="font-semibold">
                indicative only and do not constitute guaranteed returns.
              </span>
            </li>
            <li>
              Your funds and rewards may be shown across different wallet
              balances (such as capital, trading profits, and network/MLM
              commissions). These balances are updated based on deposits,
              profits, commissions, internal transfers, and withdrawals.
            </li>
            <li>
              We may revise plan parameters (including minimums, fees, and
              limits) at any time, and such changes may apply to future
              deposits, renewals, or performance periods.
            </li>
          </ul>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            4. Deposits, Withdrawals &amp; Payouts
          </h2>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>
              Deposits are credited after we receive and verify your payment and
              any required supporting details.
            </li>
            <li>
              Withdrawals are subject to eligibility checks, plan rules, wallet
              balances, KYC status, and internal risk controls.
            </li>
            <li>
              We may impose minimum/maximum withdrawal amounts, processing
              windows, fees, and frequency limits.
            </li>
            <li>
              Payout timelines can be affected by banking partners, payment
              networks, and operational constraints. We are not liable for
              delays outside our direct control.
            </li>
          </ul>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            5. Arbitrage, Trading &amp; Market Risk
          </h2>
          <p className="text-gray-700 text-sm mb-2">
            The Platform may use internal models to execute arbitrage or other
            trading strategies on your behalf under a plan. You acknowledge and
            agree that:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>
              All crypto and market-linked strategies involve risk, including
              possible loss of capital.
            </li>
            <li>
              Arbitrage opportunities depend on price differences, liquidity,
              exchange reliability, and technology. They are{" "}
              <span className="font-semibold">not risk-free</span>.
            </li>
            <li>
              Past performance or historical illustrations do not guarantee
              future results.
            </li>
          </ul>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            6. Referral, Network &amp; Rewards
          </h2>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>
              Referral and network rewards (including MLM-style commissions and
              milestone gifts) are subject to the then-current plan rules and
              eligibility criteria.
            </li>
            <li>
              We may modify or discontinue any referral or reward program at any
              time, including the structure, rates, caps, or qualification
              conditions.
            </li>
            <li>
              You must not use spam, misrepresentation, or misleading promises
              to promote the Platform.
            </li>
          </ul>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            7. Prohibited Activities
          </h2>
          <p className="text-gray-700 text-sm mb-2">
            You agree not to use the Platform for any illegal, abusive, or
            harmful purpose, including but not limited to:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>Money laundering, terrorist financing, or fraud.</li>
            <li>Attempting to bypass security or KYC controls.</li>
            <li>
              Interfering with the integrity or performance of our systems.
            </li>
            <li>
              Reverse engineering, scraping, or unauthorized automated access.
            </li>
          </ul>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            8. Suspension &amp; Termination
          </h2>
          <p className="text-gray-700 text-sm">
            We may suspend, restrict, or terminate your access to the Platform
            at our discretion, including where we suspect breach of these Terms,
            suspicious activity, or required by law or regulators. We may
            withhold or delay withdrawals while we investigate such activity.
          </p>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            9. Limitation of Liability
          </h2>
          <p className="text-gray-700 text-sm">
            To the maximum extent permitted by law, the Platform and all related
            services are provided on an &quot;as is&quot; and &quot;as
            available&quot; basis. We are not liable for indirect, incidental,
            special, or consequential losses, or for loss of profits, data, or
            opportunity arising from your use of the Platform. Our aggregate
            liability, if any, will be limited to the fees directly paid to us
            by you for the relevant service in the preceding three (3) months.
          </p>
        </section>

        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            10. Changes to These Terms
          </h2>
          <p className="text-gray-700 text-sm">
            We may update these Terms from time to time. When we do, we will
            update the &quot;Last updated&quot; date above and may notify you by
            email, in-app notification, or other reasonable means. Your
            continued use of the Platform after changes take effect constitutes
            acceptance of the updated Terms.
          </p>
        </section>

        <section className="mb-10">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            11. Contact
          </h2>
          <p className="text-gray-700 text-sm">
            If you have questions about these Terms, you can contact us at:
          </p>
          <p className="text-gray-700 text-sm mt-1">
            <span className="font-semibold">Email:</span>{" "}
            <a
              href="mailto:support@tradeict.network"
              className="text-primary hover:underline"
            >
              support@tradeict.network
            </a>
          </p>
        </section>

        <p className="text-xs text-gray-500">
          This document is a general template and does not constitute legal
          advice. You are responsible for understanding how applicable laws and
          regulations apply to your use of the Platform.
        </p>
      </div>
    </div>
  );
};

export default TermsAndConditions;
