import React, { useState, useEffect } from 'react';
import MobileLayout from '../../components/MobileLayout';
import { useAuth } from '../../context/AuthContext';
import api from '../../utils/api';
import { formatIndianCurrency } from '../../utils/formatters';
import { Users, Share2, Award, TrendingUp, Copy, Check, Mail, MessageSquare } from 'lucide-react';



const Network = () => {
  const { user } = useAuth();
  const [copied, setCopied] = useState(false);
  const [mlmData, setMlmData] = useState(null);
  const [rewards, setRewards] = useState([]);
  const [networkTree, setNetworkTree] = useState(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchMLMData();
  }, []);

  const fetchMLMData = async () => {
    try {
      const [summaryRes, rewardsRes, treeRes] = await Promise.all([
        api.get('/mlm/earnings-summary'),
        api.get('/mlm/rewards'),
        api.get('/mlm/network-tree'),
      ]);
      setMlmData(summaryRes.data);
      setRewards(rewardsRes.data);
      setNetworkTree(treeRes.data);
      setLoading(false);
    } catch (err) {
      console.error('Failed to fetch MLM data:', err);
      setLoading(false);
    }
  };

  const handleShare = (method) => {
    const referralLink = `${window.location.origin}/register?ref=${user?.referralCode}`;
    const message = `Join me on Tradeict Network! Earn up to 10% monthly returns + MLM commissions. Use my referral code: ${user?.referralCode}`;
    
    if (method === 'whatsapp') {
      window.open(`https://wa.me/?text=${encodeURIComponent(message + ' ' + referralLink)}`, '_blank');
    } else if (method === 'sms') {
      window.open(`sms:?body=${encodeURIComponent(message + ' ' + referralLink)}`);
    } else if (method === 'email') {
      window.open(`mailto:?subject=Join Tradeict Network&body=${encodeURIComponent(message + '\n\n' + referralLink)}`);
    } else if (method === 'copy') {
      navigator.clipboard.writeText(referralLink);
      setCopied(true);
      setTimeout(() => setCopied(false), 2000);
    }
  };

  if (loading) {
    return (
      <MobileLayout>
        <div className="flex items-center justify-center h-full">
          <div className="animate-spin rounded-full h-12 w-12 border-4 border-primary border-t-transparent"></div>
        </div>
      </MobileLayout>
    );
  }

  return (
    <MobileLayout>
      <div className="p-4 space-y-4 pb-6">
        <div>
          <h1 className="text-2xl font-heading font-bold text-gray-900">Referral Network</h1>
          <p className="text-sm text-gray-600">Build your team, earn rewards</p>
        </div>

        {/* Level Card */}
        <div className="bg-gradient-to-br from-primary to-primary-dark rounded-2xl p-6 text-white">
          <p className="text-sm opacity-90 mb-2">Your Current Level</p>
          <h2 className="text-3xl font-bold mb-1">Associate</h2>
          <p className="text-sm opacity-75">1.0% Profit Share Commission</p>
        </div>

        {/* Network Stats */}
        <div className="grid grid-cols-3 gap-3">
          <div className="bg-white rounded-lg p-4 border border-gray-200 text-center">
            <Users className="w-6 h-6 text-primary mx-auto mb-2" />
            <p className="text-2xl font-bold text-gray-900">
              {mlmData?.direct_referrals?.prime_count + mlmData?.direct_referrals?.premium_count || 0}
            </p>
            <p className="text-xs text-gray-600">Direct Referrals</p>
          </div>
          <div className="bg-white rounded-lg p-4 border border-gray-200 text-center">
            <TrendingUp className="w-6 h-6 text-success mx-auto mb-2" />
            <p className="text-2xl font-bold text-gray-900">0</p>
            <p className="text-xs text-gray-600">Total Team</p>
          </div>
          <div className="bg-white rounded-lg p-4 border border-gray-200 text-center">
            <Award className="w-6 h-6 text-warning mx-auto mb-2" />
            <p className="text-lg font-bold text-gray-900">
              {formatIndianCurrency(mlmData?.totals?.commission_lifetime || 0)}
            </p>
            <p className="text-xs text-gray-600">Commission</p>
          </div>
        </div>

        {/* Referral Share Card */}
        <div className="bg-white rounded-xl p-4 border border-gray-200">
          <h3 className="font-semibold text-gray-900 mb-3">Share Your Referral Link</h3>
          <div className="flex items-center gap-2 bg-gray-50 rounded-lg p-3 mb-3">
            <code className="flex-1 text-xs font-mono text-gray-700 truncate">
              {user?.referralCode}
            </code>
            <button onClick={() => handleShare('copy')} className="p-2 bg-primary text-white rounded-lg">
              {copied ? <Check className="w-5 h-5" /> : <Copy className="w-5 h-5" />}
            </button>
          </div>
          
          <div className="grid grid-cols-3 gap-2">
            <button onClick={() => handleShare('whatsapp')} className="bg-green-500 text-white py-3 rounded-lg font-semibold text-sm">
              WhatsApp
            </button>
            <button onClick={() => handleShare('sms')} className="bg-blue-500 text-white py-3 rounded-lg font-semibold text-sm">
              SMS
            </button>
            <button onClick={() => handleShare('email')} className="bg-gray-700 text-white py-3 rounded-lg font-semibold text-sm">
              Email
            </button>
          </div>
        </div>

        {/* Direct Referral Rewards */}
        <div className="bg-white rounded-xl p-4 border border-gray-200">
          <h3 className="font-semibold text-gray-900 mb-2">Direct Referral Rewards</h3>
          <p className="text-xs text-gray-600 mb-4">
            Earn <strong>$100 (Prime)</strong> or <strong>$300 (Premium)</strong> per referral after activation + KYC.
          </p>
          <div className="grid grid-cols-2 gap-3">
            <div className="bg-primary-light rounded-lg p-3">
              <p className="text-xs text-gray-600 mb-1">Prime</p>
              <p className="text-2xl font-bold text-primary">{mlmData?.direct_referrals?.prime_count || 0}</p>
            </div>
            <div className="bg-success-light rounded-lg p-3">
              <p className="text-xs text-gray-600 mb-1">Premium</p>
              <p className="text-2xl font-bold text-success">{mlmData?.direct_referrals?.premium_count || 0}</p>
            </div>
          </div>
          <div className="bg-gray-50 rounded-lg p-3 mt-3">
            <div className="flex justify-between">
              <span className="text-sm text-gray-600">Total Earned</span>
              <span className="text-lg font-mono font-bold text-success">${mlmData?.direct_referrals?.total_paid_usd || 0}</span>
            </div>
          </div>
        </div>

        {/* Commission Table */}
        <div className="bg-white rounded-xl p-4 border border-gray-200">
          <h3 className="font-semibold text-gray-900 mb-3">Commission on Team Profits</h3>
          <div className="overflow-x-auto">
            <table className="w-full text-xs">
              <thead>
                <tr className="border-b border-gray-200">
                  <th className="text-left py-2 text-gray-600 font-semibold">Level</th>
                  <th className="text-right py-2 text-gray-600 font-semibold">Rate</th>
                  <th className="text-right py-2 text-gray-600 font-semibold">Earned</th>
                  <th className="text-right py-2 text-gray-600 font-semibold">30d</th>
                </tr>
              </thead>
              <tbody>
                {mlmData?.per_level_commissions?.map((level) => (
                  <tr key={level.level} className="border-b border-gray-100">
                    <td className="py-2 font-medium text-gray-900">L{level.level}</td>
                    <td className="text-right py-2 text-primary font-semibold">{level.rate}%</td>
                    <td className="text-right py-2 font-mono text-gray-900">{formatIndianCurrency(level.lifetime)}</td>
                    <td className="text-right py-2 font-mono text-success">{formatIndianCurrency(level.last_30d)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>



        {/* Referral Network Tree */}
        <div className="bg-white rounded-xl p-4 border border-gray-200">
          <div className="flex items-center gap-2 mb-3">
            <Users className="w-5 h-5 text-primary" />
            <h3 className="font-semibold text-gray-900">My Referral Network</h3>
          </div>
          <p className="text-xs text-gray-600 mb-4">
            Total Network: <strong>{networkTree?.total_network || 0} members</strong> across 10 levels
          </p>
          
          {networkTree && networkTree.total_network > 0 ? (
            <div className="space-y-4">
              {Object.keys(networkTree.by_level).map((levelKey) => {
                const levelReferrals = networkTree.by_level[levelKey];
                if (levelReferrals.length === 0) return null;
                
                return (
                  <div key={levelKey} className="border-l-4 border-primary pl-3">
                    <h4 className="text-sm font-semibold text-primary mb-2">{levelKey} ({levelReferrals.length} members)</h4>
                    <div className="space-y-2">
                      {levelReferrals.map((ref) => (
                        <div key={ref.id} className="bg-gray-50 rounded-lg p-3">
                          <div className="flex items-center justify-between">
                            <div>
                              <p className="font-semibold text-sm text-gray-900">{ref.name}</p>
                              <p className="text-xs text-gray-600">{ref.phone}</p>
                              <p className="text-xs text-gray-500">{ref.email}</p>
                            </div>
                            <div className="text-right">
                              <p className="text-sm font-mono font-bold text-primary">
                                {formatIndianCurrency(ref.capitalBalance)}
                              </p>
                              <p className="text-xs text-gray-500">Capital</p>
                            </div>
                          </div>
                        </div>
                      ))}
                    </div>
                  </div>
                );
              })}
            </div>
          ) : (
            <div className="text-center py-6">
              <Users className="w-12 h-12 text-gray-300 mx-auto mb-2" />
              <p className="text-sm text-gray-600">No referrals yet</p>
              <p className="text-xs text-gray-500 mt-1">Start sharing your referral link!</p>
            </div>
          )}
        </div>

        {/* Milestone Rewards */}
        <div className="bg-white rounded-xl p-4 border border-gray-200">
          <h3 className="font-semibold text-gray-900 mb-3">Milestone Rewards</h3>
          <div className="space-y-3">
            {rewards.map((reward) => (
              <div key={reward.level} className="bg-gray-50 rounded-lg overflow-hidden border border-gray-200">
                <div className="grid grid-cols-3 gap-3 p-3">
                  <div className="col-span-1">
                    <img src={reward.imageUrl} alt={reward.physicalReward} className="w-full h-20 object-cover rounded-lg" loading="lazy" onError={(e) => { e.target.src = 'data:image/svg+xml,<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100"><rect fill="%23E5E7EB" width="100" height="100"/></svg>'; }} />
                  </div>
                  <div className="col-span-2">
                    <div className="flex items-start justify-between mb-1">
                      <div>
                        <span className="inline-block bg-primary text-white text-xs font-bold px-2 py-0.5 rounded">L{reward.level}</span>
                        <h4 className="font-bold text-sm text-gray-900 mt-1">{reward.title}</h4>
                      </div>
                      <span className="text-xs font-semibold text-primary">{reward.profitSharePercent}%</span>
                    </div>
                    <p className="text-xs text-gray-700 font-semibold mb-1">${reward.cashRewardUsd.toLocaleString()}</p>
                    <p className="text-xs text-gray-600 line-clamp-2">{reward.physicalReward}</p>
                  </div>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>
    </MobileLayout>
  );
};

export default Network;