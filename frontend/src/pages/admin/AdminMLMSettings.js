import React, { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import { formatIndianCurrency } from '../../utils/formatters';
import {
  Settings,
  Layers,
  Gift,
  Award,
  Shield,
  Users,
  TrendingUp,
  ChevronRight,
  Star,
  Crown,
  Trophy,
} from 'lucide-react';

const LEVEL_COLORS = [
  '#3b82f6', '#6366f1', '#8b5cf6', '#a855f7', '#d946ef',
  '#ec4899', '#f43f5e', '#f97316', '#eab308', '#22c55e',
];

const AdminMLMSettings = () => {
  const [settings, setSettings] = useState({ commission_rates: [], referral_reward: {} });
  const [rewards, setRewards] = useState([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => { fetchSettings(); }, []);

  const fetchSettings = async () => {
    try {
      const [settingsRes, rewardsRes] = await Promise.all([
        api.get('/mlm/settings'),
        api.get('/mlm/rewards-table'),
      ]);
      setSettings(settingsRes.data);
      setRewards(rewardsRes.data);
    } catch (err) {
      console.error('Failed to fetch settings:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <Layout>
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-10 w-10 border-4 border-blue-500 border-t-transparent" />
        </div>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-2xl font-bold text-gray-900">MLM Settings</h1>
          <p className="text-sm text-gray-500 mt-0.5">Commission rates, referral rewards, and milestones</p>
        </div>

        {/* Commission Rates */}
        <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Layers className="w-5 h-5 text-blue-500" />
            <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wider">10-Level Commission Rates</h2>
          </div>
          <div className="grid grid-cols-5 gap-3">
            {settings.commission_rates.map((rate, idx) => {
              const color = LEVEL_COLORS[idx] || '#6b7280';
              return (
                <div
                  key={idx}
                  className="rounded-xl p-3 text-center transition-all hover:shadow-md"
                  style={{ backgroundColor: `${color}10`, border: `2px solid ${color}25` }}
                >
                  <p className="text-[10px] font-bold uppercase tracking-wider" style={{ color }}>
                    Level {idx + 1}
                  </p>
                  <p className="text-xl font-bold mt-1" style={{ color }}>{rate}%</p>
                </div>
              );
            })}
          </div>
          <p className="text-xs text-gray-400 mt-4">
            Commission decreases by 0.1% per level (L1: 1.0% → L10: 0.1%)
          </p>
        </div>

        {/* Referral Rewards */}
        <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Gift className="w-5 h-5 text-purple-500" />
            <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wider">Direct Referral Rewards</h2>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="rounded-xl p-5 bg-gradient-to-br from-blue-50 to-indigo-50 border border-blue-200">
              <div className="flex items-center gap-2 mb-3">
                <Star className="w-5 h-5 text-blue-500" />
                <span className="text-xs font-bold text-blue-700 uppercase">Prime Plan</span>
              </div>
              <p className="text-3xl font-bold text-blue-600">${settings.referral_reward.prime}</p>
              <p className="text-xs text-gray-500 mt-1">One-time reward per referral</p>
            </div>
            <div className="rounded-xl p-5 bg-gradient-to-br from-emerald-50 to-green-50 border border-emerald-200">
              <div className="flex items-center gap-2 mb-3">
                <Crown className="w-5 h-5 text-emerald-500" />
                <span className="text-xs font-bold text-emerald-700 uppercase">Premium Plan</span>
              </div>
              <p className="text-3xl font-bold text-emerald-600">${settings.referral_reward.premium}</p>
              <p className="text-xs text-gray-500 mt-1">One-time reward per referral</p>
            </div>
          </div>

          <div className="mt-4 flex items-center gap-2 bg-gray-50 rounded-lg p-3">
            <Shield className="w-4 h-4 text-gray-500 shrink-0" />
            <p className="text-xs text-gray-600">
              KYC Approval Required: <span className="font-bold">{settings.referral_reward.requireKycApproved ? 'Yes' : 'No'}</span>
              <span className="text-gray-400"> — Reward is paid only after referral's KYC is approved</span>
            </p>
          </div>
        </div>

        {/* Milestone Rewards */}
        <div className="bg-white rounded-xl border border-gray-200 p-5 shadow-sm">
          <div className="flex items-center gap-2 mb-4">
            <Trophy className="w-5 h-5 text-amber-500" />
            <h2 className="text-sm font-bold text-gray-900 uppercase tracking-wider">Milestone Rewards</h2>
          </div>

          <div className="space-y-3">
            {rewards.map((reward, i) => (
              <div
                key={reward.level}
                className="rounded-xl border border-gray-200 p-4 hover:shadow-md transition-all bg-gradient-to-r from-white to-gray-50"
              >
                <div className="flex items-center gap-4">
                  {reward.imageUrl ? (
                    <img
                      src={reward.imageUrl}
                      alt={reward.physicalReward}
                      className="w-14 h-14 object-cover rounded-xl border border-gray-200 shrink-0"
                    />
                  ) : (
                    <div className="w-14 h-14 rounded-xl bg-gray-100 flex items-center justify-center shrink-0">
                      <Award className="w-6 h-6 text-gray-300" />
                    </div>
                  )}
                  <div className="flex-1 grid grid-cols-2 sm:grid-cols-4 gap-3">
                    <div>
                      <p className="text-[10px] text-gray-400 uppercase font-bold">Level</p>
                      <p className="text-sm font-bold text-gray-900">L{reward.level} — {reward.title}</p>
                    </div>
                    <div>
                      <p className="text-[10px] text-gray-400 uppercase font-bold">Profit Share</p>
                      <p className="text-sm font-bold text-blue-600">{reward.profitSharePercent}%</p>
                    </div>
                    <div>
                      <p className="text-[10px] text-gray-400 uppercase font-bold">Cash Reward</p>
                      <p className="text-sm font-bold text-green-600">${reward.cashRewardUsd?.toLocaleString()}</p>
                    </div>
                    <div>
                      <p className="text-[10px] text-gray-400 uppercase font-bold">Physical Reward</p>
                      <p className="text-sm text-gray-700">{reward.physicalReward}</p>
                    </div>
                  </div>
                </div>
              </div>
            ))}

            {rewards.length === 0 && (
              <div className="text-center py-12">
                <Trophy className="w-10 h-10 text-gray-300 mx-auto mb-3" />
                <p className="text-gray-400 text-sm">No milestones configured</p>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default AdminMLMSettings;