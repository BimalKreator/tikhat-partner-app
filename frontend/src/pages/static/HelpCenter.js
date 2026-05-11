import React from "react";

const HelpCenter = () => {
  const faqs = [
    {
      q: "How do I create an account?",
      a: "Click on Register, complete the basic details, verify your contact information, and follow the onboarding steps. Once your account is created, you can start KYC and explore plans.",
    },
    {
      q: "Why do I need to complete KYC?",
      a: "KYC is required to comply with regulations, prevent misuse of the platform, and enable deposits, withdrawals, and higher limits.",
    },
    {
      q: "How do deposits work?",
      a: "After logging in, go to the Deposits section, choose your plan, follow the payment instructions, and submit the required reference details. Once we verify the payment, your wallet and plan status are updated.",
    },
    {
      q: "How can I withdraw funds?",
      a: "Complete KYC, add and verify a beneficiary (bank or UPI), then create a withdrawal request from the Withdrawals section. Requests are processed based on plan rules, wallet balances, and internal checks.",
    },
    {
      q: "What are Prime and Premium plans?",
      a: "These are structured investment plans with defined minimum amounts, indicative return ranges, and lock-in periods. Check the Plans page in your dashboard for the latest details and rules.",
    },
    {
      q: "How does the referral program work?",
      a: "You receive a unique referral link or code. When verified users join and participate under your network, you may earn commissions and milestone rewards according to the current MLM/reward structure.",
    },
    {
      q: "How do I raise a support ticket?",
      a: "Use the Support or Help section in the app to submit a ticket with your query type, description, and any attachments. You can track ticket status from the same section.",
    },
  ];

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-5xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <header className="mb-8 text-center">
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-gray-900 mb-3">
            Help Center
          </h1>
          <p className="text-gray-600">
            Find quick answers to common questions about using Tradeict Network.
          </p>
        </header>

        {/* FAQ list */}
        <section className="mb-10">
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Frequently Asked Questions
          </h2>
          <div className="space-y-4">
            {faqs.map((item, idx) => (
              <details
                key={idx}
                className="border border-gray-200 rounded-xl p-4 group"
              >
                <summary className="flex justify-between items-center cursor-pointer">
                  <span className="text-sm font-semibold text-gray-900">
                    {item.q}
                  </span>
                  <span className="ml-4 text-xs text-gray-500 group-open:hidden">
                    +
                  </span>
                  <span className="ml-4 text-xs text-gray-500 hidden group-open:inline">
                    −
                  </span>
                </summary>
                <p className="mt-3 text-sm text-gray-700 leading-relaxed">
                  {item.a}
                </p>
              </details>
            ))}
          </div>
        </section>

        {/* Contact / ticket reminder */}
        <section>
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Still Need Help?
          </h2>
          <p className="text-gray-700 text-sm mb-3">
            If you cannot find the answer you are looking for, you can:
          </p>
          <ul className="list-disc list-inside text-gray-700 text-sm space-y-1 mb-4">
            <li>Open a support ticket from your in-app Support section.</li>
            <li>
              Email us with your registered email and a clear description of the
              issue.
            </li>
          </ul>

          <p className="text-gray-700 text-sm">
            <span className="font-semibold">Support Email:</span>{" "}
            <a
              href="mailto:support@tradeict.network"
              className="text-primary hover:underline"
            >
              support@tradeict.network
            </a>
          </p>
        </section>
      </div>
    </div>
  );
};

export default HelpCenter;
