import React from "react";

const PrivacyPolicy = () => {
  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <header className="mb-8">
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-gray-900 mb-3">
            Privacy Policy
          </h1>
          <p className="text-sm text-gray-500">
            Last updated: 27 November 2025
          </p>
        </header>

        <p className="text-sm text-gray-600 mb-6">
          This Privacy Policy explains how Tradeict Network (&quot;we&quot;,
          &quot;us&quot;, or &quot;our&quot;) collects, uses, shares, and
          protects your information when you use our Platform, including our web
          and mobile applications, dashboards, and related services.
        </p>

        {/* Data we collect */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            1. Information We Collect
          </h2>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>
              <span className="font-semibold">Account Information:</span> name,
              email, phone number, password (stored as a hash), referral
              details, and basic profile fields.
            </li>
            <li>
              <span className="font-semibold">KYC &amp; Compliance Data:</span>{" "}
              identity documents, address details, and other proofs you provide
              for verification as required by our policies or applicable law.
            </li>
            <li>
              <span className="font-semibold">Financial &amp; Transaction Data:</span>{" "}
              deposit details, plan selections, wallet balances, withdrawals,
              referral/commission payouts, and transaction histories.
            </li>
            <li>
              <span className="font-semibold">Technical Data:</span> device and
              browser information, IP address, approximate location, log files,
              and usage analytics such as pages viewed and actions taken.
            </li>
            <li>
              <span className="font-semibold">Support &amp; Communication:</span>{" "}
              messages sent via support tickets, in-app communication, or
              contact forms, plus metadata like timestamps and status.
            </li>
          </ul>
        </section>

        {/* How we use data */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            2. How We Use Your Information
          </h2>
          <p className="text-gray-700 text-sm mb-2">
            We use your information to:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>Create and maintain your account and wallet.</li>
            <li>
              Verify your identity and eligibility, including performing KYC and
              other compliance checks.
            </li>
            <li>
              Process deposits, withdrawals, plan activations, profit postings,
              and referral rewards.
            </li>
            <li>
              Provide dashboards, statements, and transaction history so you can
              track your activity and balances.
            </li>
            <li>
              Detect, investigate, and prevent fraud, abuse, or unauthorized
              access.
            </li>
            <li>
              Improve the Platform, monitor performance, and develop new
              features.
            </li>
            <li>
              Communicate with you about account activity, security alerts,
              product updates, and support.
            </li>
          </ul>
        </section>

        {/* Cookies & local storage */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            3. Cookies, Local Storage &amp; Similar Technologies
          </h2>
          <p className="text-gray-700 text-sm mb-2">
            We may use cookies, local storage, and similar technologies to:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>Keep you logged in and manage your session securely.</li>
            <li>
              Remember your preferences (for example, interface settings or
              filters).
            </li>
            <li>Gather usage information and analytics.</li>
          </ul>
          <p className="text-gray-700 text-sm mt-2">
            You can control cookies through your browser settings, but disabling
            certain cookies may affect the functionality of the Platform.
          </p>
        </section>

        {/* Sharing data */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            4. How We Share Your Information
          </h2>
          <p className="text-gray-700 text-sm mb-2">
            We do not sell your personal data. We may share your information in
            the following situations:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>
              <span className="font-semibold">Service Providers:</span> with
              third-party vendors who help us with identity verification,
              payment processing, communications, analytics, infrastructure, and
              security.
            </li>
            <li>
              <span className="font-semibold">Legal &amp; Compliance:</span>{" "}
              when required by law, regulation, court order, or competent
              authority, or to enforce our rights and protect our users.
            </li>
            <li>
              <span className="font-semibold">Business Transfers:</span> in
              connection with a merger, acquisition, restructuring, or sale of
              assets, where permitted by applicable law.
            </li>
          </ul>
        </section>

        {/* Data retention */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            5. Data Retention
          </h2>
          <p className="text-gray-700 text-sm">
            We retain your information for as long as necessary to provide the
            Platform, comply with legal and regulatory obligations, resolve
            disputes, enforce our agreements, and maintain appropriate business
            records. Retention periods may vary depending on the type of data
            and applicable law.
          </p>
        </section>

        {/* Security */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            6. Security
          </h2>
          <p className="text-gray-700 text-sm">
            We use technical and organizational measures designed to protect
            your information, including credential hashing, access controls, and
            audit logs. However, no system is 100% secure, and we cannot
            guarantee absolute security of your data. You are responsible for
            keeping your login credentials safe and notifying us immediately if
            you suspect unauthorized access.
          </p>
        </section>

        {/* Your rights */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            7. Your Choices &amp; Rights
          </h2>
          <p className="text-gray-700 text-sm mb-2">
            Depending on your jurisdiction, you may have certain rights over
            your personal data, such as:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1">
            <li>Accessing the information we hold about you.</li>
            <li>Requesting correction of inaccurate or incomplete data.</li>
            <li>
              Requesting deletion of your data, subject to legal and contractual
              obligations.
            </li>
            <li>
              Objecting to or restricting certain types of processing, where
              allowed by law.
            </li>
          </ul>
          <p className="text-gray-700 text-sm mt-2">
            To exercise these rights, contact us using the details in the
            &quot;Contact Us&quot; section below. We may need to verify your
            identity before acting on your request.
          </p>
        </section>

        {/* Children */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            8. Children&apos;s Privacy
          </h2>
          <p className="text-gray-700 text-sm">
            The Platform is not intended for use by children. We do not
            knowingly collect personal data from individuals who do not meet our
            eligibility requirements. If you believe a minor has provided us
            with personal data, please contact us so we can take appropriate
            action.
          </p>
        </section>

        {/* Changes */}
        <section className="mb-6">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            9. Changes to This Policy
          </h2>
          <p className="text-gray-700 text-sm">
            We may update this Privacy Policy from time to time. When we do, we
            will update the &quot;Last updated&quot; date above and may notify
            you by email, in-app message, or other reasonable means. Your
            continued use of the Platform after changes take effect indicates
            your acceptance of the updated Policy.
          </p>
        </section>

        {/* Contact */}
        <section className="mb-10">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            10. Contact Us
          </h2>
          <p className="text-gray-700 text-sm">
            If you have questions about this Privacy Policy or how we handle
            your data, you can reach us at:
          </p>
          <p className="text-gray-700 text-sm mt-1">
            <span className="font-semibold">Email:</span>{" "}
            <a
              href="mailto:privacy@tradeict.network"
              className="text-primary hover:underline"
            >
              privacy@tradeict.network
            </a>
          </p>
        </section>

        <p className="text-xs text-gray-500">
          This Policy is a general template and may need to be adapted to comply
          with specific laws in your country or region. Consult a qualified
          legal professional for guidance.
        </p>
      </div>
    </div>
  );
};

export default PrivacyPolicy;
