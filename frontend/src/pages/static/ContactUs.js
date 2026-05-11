import React, { useState } from "react";

const ContactUs = () => {
  const [form, setForm] = useState({
    name: "",
    email: "",
    category: "general",
    message: "",
  });

  const handleChange = (e) => {
    const { name, value } = e.target;
    setForm((f) => ({ ...f, [name]: value }));
  };

  const handleSubmit = (e) => {
    e.preventDefault();
    // You can later POST this to your backend /support endpoint
    // For now, just show a basic browser alert
    alert("Thanks for reaching out. Our team will review your message.");
    setForm({ name: "", email: "", category: "general", message: "" });
  };

  return (
    <div className="min-h-screen bg-white">
      <div className="max-w-3xl mx-auto px-4 sm:px-6 lg:px-8 py-16">
        <header className="mb-8">
          <h1 className="text-3xl md:text-4xl font-heading font-bold text-gray-900 mb-3">
            Contact Us
          </h1>
          <p className="text-gray-600 text-sm">
            Have questions about your account, plans, or withdrawals? Reach out
            to us using the form below or via email.
          </p>
        </header>

        {/* Contact details */}
        <section className="mb-8">
          <h2 className="text-xl font-semibold text-gray-900 mb-2">
            Support Details
          </h2>
          <div className="grid sm:grid-cols-2 gap-4 text-sm text-gray-700">
            <div className="border border-gray-200 rounded-xl p-4">
              <p className="font-semibold mb-1">General &amp; Account</p>
              <p>
                Email:{" "}
                <a
                  href="mailto:support@tradeict.network"
                  className="text-primary hover:underline"
                >
                  support@tradeict.network
                </a>
              </p>
            </div>
            <div className="border border-gray-200 rounded-xl p-4">
              <p className="font-semibold mb-1">Compliance &amp; Data</p>
              <p>
                Email:{" "}
                <a
                  href="mailto:privacy@tradeict.network"
                  className="text-primary hover:underline"
                >
                  privacy@tradeict.network
                </a>
              </p>
            </div>
          </div>
        </section>

        {/* Contact form */}
        <section>
          <h2 className="text-xl font-semibold text-gray-900 mb-4">
            Send Us a Message
          </h2>
          <form
            onSubmit={handleSubmit}
            className="bg-gray-50 border border-gray-200 rounded-xl p-6 space-y-4"
          >
            <div>
              <label className="block text-sm font-semibold text-gray-800 mb-1">
                Full Name
              </label>
              <input
                type="text"
                name="name"
                required
                value={form.name}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary text-sm"
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-800 mb-1">
                Email Address
              </label>
              <input
                type="email"
                name="email"
                required
                value={form.email}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary text-sm"
              />
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-800 mb-1">
                Category
              </label>
              <select
                name="category"
                value={form.category}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary text-sm"
              >
                <option value="general">General Query</option>
                <option value="account">Account / Login</option>
                <option value="deposits">Deposits / Plans</option>
                <option value="withdrawals">Withdrawals / Payouts</option>
                <option value="referral">Referral / MLM</option>
                <option value="compliance">Compliance / KYC / Data</option>
              </select>
            </div>

            <div>
              <label className="block text-sm font-semibold text-gray-800 mb-1">
                Message
              </label>
              <textarea
                name="message"
                required
                rows={4}
                value={form.message}
                onChange={handleChange}
                className="w-full px-3 py-2 border border-gray-300 rounded-lg focus:outline-none focus:ring-2 focus:ring-primary focus:border-primary text-sm resize-none"
                placeholder="Please include as much detail as possible, including any relevant transaction IDs or screenshots."
              />
            </div>

            <button
              type="submit"
              className="w-full md:w-auto inline-flex justify-center px-6 py-3 rounded-lg bg-primary text-white font-semibold text-sm hover:bg-primary-hover focus:outline-none focus:ring-2 focus:ring-offset-2 focus:ring-primary"
            >
              Submit
            </button>
          </form>
        </section>
      </div>
    </div>
  );
};

export default ContactUs;
