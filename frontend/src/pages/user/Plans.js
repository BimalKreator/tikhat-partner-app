import React, { useState, useEffect } from 'react';
import { useNavigate } from 'react-router-dom';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import { formatIndianCurrency } from '../../utils/formatters';
import { TrendingUp, Calendar, Lock, CheckCircle, Zap, Shield } from 'lucide-react';

const Plans = () => {
  const navigate = useNavigate();
  const [plans, setPlans] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchPlans();
  }, []);

  const fetchPlans = async () => {
    try {
      const response = await api.get('/plans');
      setPlans(response.data);
      setLoading(false);
    } catch (err) {
      console.error('Failed to fetch plans:', err);
      setLoading(false);
    }
  };

  const handleInvestNow = (planId) => {
    navigate(`/deposits?planId=${planId}`);
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary border-t-transparent"></div>
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-8">
        {/* Header */}
        <div className="text-center max-w-3xl mx-auto">
          <h1 className="text-4xl font-heading font-bold text-gray-900 mb-4" data-testid="plans-page-title">
            Choose Your Investment Plan
          </h1>
          <p className="text-lg text-gray-600">
            Start your investment journey with flexible plans designed for growth
          </p>
        </div>

        {/* Disclaimer */}
        <div className="bg-warning-light border-l-4 border-warning p-4 rounded max-w-4xl mx-auto" data-testid="plans-disclaimer">
          <p className="text-sm text-gray-700">
            <strong>Important:</strong> Returns are 'up to' and not guaranteed. Actual performance may vary based on market conditions.
          </p>
        </div>

        {/* Plans Grid */}
        <div className="grid grid-cols-1 md:grid-cols-2 gap-8 max-w-6xl mx-auto">
          {plans.map((plan, index) => {
            const isPremium = plan.name === 'Premium';
            
            return (
              <div
                key={plan.id}
                className={`bg-white rounded-2xl shadow-lg overflow-hidden transform transition-all duration-300 hover:scale-105 hover:shadow-xl ${
                  isPremium ? 'border-2 border-primary ring-4 ring-primary-light' : 'border border-gray-200'
                }`}
                data-testid={`plan-card-${plan.name.toLowerCase()}`}
              >
                {/* Plan Header */}
                <div className={`p-6 ${isPremium ? 'bg-gradient-to-br from-primary to-primary-dark' : 'bg-surface'}`}>
                  <div className="flex items-center justify-between mb-2">
                    <h2 className={`text-2xl font-heading font-bold ${isPremium ? 'text-white' : 'text-gray-900'}`}>
                      {plan.name}
                    </h2>
                    {isPremium && (
                      <span className="bg-white/20 text-white px-3 py-1 rounded-full text-xs font-semibold uppercase">
                        Most Popular
                      </span>
                    )}
                  </div>
                  <div className={`text-4xl font-mono font-bold mb-2 ${isPremium ? 'text-white' : 'text-primary'}`}>
                    Up to {plan.maxMonthlyReturnPercent}%
                  </div>
                  <p className={`text-sm ${isPremium ? 'text-white/90' : 'text-gray-600'}`}>
                    Monthly Returns*
                  </p>
                </div>

                {/* Plan Details */}
                <div className="p-6 space-y-6">
                  {/* Minimum Investment */}
                  <div className="flex items-center gap-3 p-4 bg-surface rounded-lg">
                    <div className="p-2 bg-primary-light rounded-lg">
                      <TrendingUp className="w-6 h-6 text-primary" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-600">Minimum Investment</p>
                      <p className="text-xl font-mono font-semibold text-gray-900">
                        {formatIndianCurrency(plan.minDeposit)}
                      </p>
                    </div>
                  </div>

                  {/* Lock-in Period */}
                  <div className="flex items-center gap-3 p-4 bg-surface rounded-lg">
                    <div className="p-2 bg-warning-light rounded-lg">
                      <Lock className="w-6 h-6 text-warning" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-600">Lock-in Period</p>
                      <p className="text-lg font-semibold text-gray-900">
                        {plan.lockInDays} Days
                      </p>
                    </div>
                  </div>

                  {/* Withdrawal Schedule */}
                  <div className="flex items-center gap-3 p-4 bg-surface rounded-lg">
                    <div className="p-2 bg-success-light rounded-lg">
                      <Calendar className="w-6 h-6 text-success" />
                    </div>
                    <div>
                      <p className="text-sm font-medium text-gray-600">Withdrawal Schedule</p>
                      <p className="text-lg font-semibold text-gray-900">
                        {plan.withdrawalSchedule.join('st, ')}st of month
                      </p>
                    </div>
                  </div>

                  {/* Perks */}
                  <div>
                    <h3 className="text-sm font-semibold text-gray-700 mb-3 uppercase tracking-wide">
                      Plan Benefits
                    </h3>
                    <ul className="space-y-2">
                      {plan.perks.map((perk, idx) => (
                        <li key={idx} className="flex items-start gap-2">
                          <CheckCircle className="w-5 h-5 text-success flex-shrink-0 mt-0.5" />
                          <span className="text-sm text-gray-700">{perk}</span>
                        </li>
                      ))}
                    </ul>
                  </div>

                  {/* CTA Button */}
                  <button
                    onClick={() => handleInvestNow(plan.id)}
                    className={`w-full py-4 rounded-lg font-semibold text-lg transition-all duration-200 ${
                      isPremium
                        ? 'bg-primary hover:bg-primary-hover text-white shadow-lg hover:shadow-xl'
                        : 'bg-gray-900 hover:bg-gray-800 text-white'
                    }`}
                    data-testid={`plan-invest-button-${plan.name.toLowerCase()}`}
                  >
                    {isPremium ? (
                      <span className="flex items-center justify-center gap-2">
                        <Zap className="w-5 h-5" />
                        Start Investing Now
                      </span>
                    ) : (
                      'Get Started'
                    )}
                  </button>
                </div>
              </div>
            );
          })}
        </div>

        {/* Bottom Info */}
        <div className="max-w-4xl mx-auto bg-gray-50 rounded-lg p-6 border border-gray-200">
          <div className="flex items-start gap-3">
            <Shield className="w-6 h-6 text-primary flex-shrink-0 mt-1" />
            <div>
              <h3 className="font-semibold text-gray-900 mb-2">KYC Required</h3>
              <p className="text-sm text-gray-600">
                Complete your KYC verification to start investing. All investments are secure and your data is protected.
                Returns are based on market performance and are not guaranteed.
              </p>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default Plans;