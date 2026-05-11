import React, { useState, useEffect } from 'react';
import Layout from '../../components/Layout';
import api from '../../utils/api';
import { formatIndianCurrency, formatIndianDateTime } from '../../utils/formatters';
import { Wallet as WalletIcon, TrendingUp, TrendingDown, Download, Filter } from 'lucide-react';

const Wallet = () => {
  const [wallet, setWallet] = useState(null);
  const [transactions, setTransactions] = useState([]);
  const [activeTab, setActiveTab] = useState('all'); // all, capital, earnings
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    fetchWalletData();
  }, []);

  const fetchWalletData = async () => {
    try {
      const [walletRes, transactionsRes] = await Promise.all([
        api.get('/wallets/me'),
        api.get('/transactions'),
      ]);
      setWallet(walletRes.data);
      setTransactions(transactionsRes.data);
      setLoading(false);
    } catch (err) {
      console.error('Failed to fetch wallet data:', err);
      setLoading(false);
    }
  };

  const filteredTransactions = transactions.filter(txn => {
    if (activeTab === 'all') return true;
    return txn.type === activeTab;
  });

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
      <div className="space-y-6">
        {/* Header */}
        <div>
          <h1 className="text-3xl font-heading font-bold text-gray-900" data-testid="wallet-page-title">
            My Wallet
          </h1>
          <p className="text-gray-600 mt-1">Manage your capital and earnings</p>
        </div>

        {/* Balance Cards */}
        <div className="grid grid-cols-1 md:grid-cols-3 gap-6">
          {/* Total Balance */}
          <div className="bg-gradient-to-br from-primary to-primary-dark rounded-lg p-6 text-white shadow-lg">
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm font-medium opacity-90">Total Balance</p>
              <WalletIcon className="w-6 h-6 opacity-75" />
            </div>
            <p className="text-3xl font-mono font-bold mb-2" data-testid="wallet-balance-total">
              {formatIndianCurrency(wallet?.totalBalance || 0)}
            </p>
            <p className="text-xs opacity-75">Capital + Earnings</p>
          </div>

          {/* Capital Balance */}
          <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm font-medium text-gray-600">Capital Balance</p>
              <div className="p-2 bg-primary-light rounded-lg">
                <TrendingUp className="w-5 h-5 text-primary" />
              </div>
            </div>
            <p className="text-2xl font-mono font-semibold text-gray-900" data-testid="wallet-balance-capital">
              {formatIndianCurrency(wallet?.capitalBalance || 0)}
            </p>
            <p className="text-xs text-gray-500 mt-2">Investment principal</p>
          </div>

          {/* Earnings Balance */}
          <div className="bg-white rounded-lg border border-gray-200 p-6 shadow-sm">
            <div className="flex items-center justify-between mb-4">
              <p className="text-sm font-medium text-gray-600">Earnings Balance</p>
              <div className="p-2 bg-success-light rounded-lg">
                <TrendingUp className="w-5 h-5 text-success" />
              </div>
            </div>
            <p className="text-2xl font-mono font-semibold text-gray-900" data-testid="wallet-balance-earnings">
              {formatIndianCurrency(wallet?.earningsBalance || 0)}
            </p>
            <p className="text-xs text-gray-500 mt-2">Profits + Commissions</p>
          </div>
        </div>

        {/* Transactions Section */}
        <div className="bg-white rounded-lg border border-gray-200 shadow-sm">
          {/* Header */}
          <div className="p-6 border-b border-gray-200">
            <div className="flex items-center justify-between flex-wrap gap-4">
              <h2 className="text-xl font-heading font-semibold text-gray-900">
                Transaction History
              </h2>
              <button className="flex items-center gap-2 px-4 py-2 border border-gray-300 rounded-lg hover:bg-gray-50 transition-colors text-sm font-medium">
                <Download className="w-4 h-4" />
                Export (Coming Soon)
              </button>
            </div>

            {/* Tabs */}
            <div className="flex gap-2 mt-4">
              <button
                onClick={() => setActiveTab('all')}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  activeTab === 'all'
                    ? 'bg-primary text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
                data-testid="wallet-tab-all"
              >
                All Transactions
              </button>
              <button
                onClick={() => setActiveTab('capital')}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  activeTab === 'capital'
                    ? 'bg-primary text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
                data-testid="wallet-tab-capital"
              >
                Capital
              </button>
              <button
                onClick={() => setActiveTab('earnings')}
                className={`px-4 py-2 rounded-lg text-sm font-medium transition-colors ${
                  activeTab === 'earnings'
                    ? 'bg-primary text-white'
                    : 'bg-gray-100 text-gray-700 hover:bg-gray-200'
                }`}
                data-testid="wallet-tab-earnings"
              >
                Earnings
              </button>
            </div>
          </div>

          {/* Transactions List */}
          <div className="p-6">
            {filteredTransactions.length > 0 ? (
              <div className="space-y-3">
                {filteredTransactions.map((txn) => (
                  <div
                    key={txn.id}
                    className="flex items-center justify-between p-4 bg-surface rounded-lg hover:bg-gray-100 transition-colors"
                    data-testid={`transaction-${txn.id}`}
                  >
                    <div className="flex items-center gap-4">
                      <div className={`p-3 rounded-lg ${
                        txn.direction === 'credit' ? 'bg-success-light' : 'bg-error-light'
                      }`}>
                        {txn.direction === 'credit' ? (
                          <TrendingUp className="w-5 h-5 text-success" />
                        ) : (
                          <TrendingDown className="w-5 h-5 text-error" />
                        )}
                      </div>
                      <div>
                        <p className="font-semibold text-gray-900 capitalize">
                          {txn.referenceType.replace('_', ' ')}
                        </p>
                        <p className="text-sm text-gray-600">
                          {formatIndianDateTime(txn.createdAt)}
                        </p>
                        {txn.meta?.level && (
                          <p className="text-xs text-gray-500 mt-1">
                            Level {txn.meta.level} Commission
                          </p>
                        )}
                      </div>
                    </div>
                    <div className="text-right">
                      <p className={`text-lg font-mono font-semibold ${
                        txn.direction === 'credit' ? 'text-success' : 'text-error'
                      }`}>
                        {txn.direction === 'credit' ? '+' : '-'}
                        {formatIndianCurrency(txn.amount)}
                      </p>
                      <span className={`inline-block text-xs font-medium px-2 py-1 rounded ${
                        txn.type === 'capital' 
                          ? 'bg-primary-light text-primary' 
                          : 'bg-success-light text-success'
                      }`}>
                        {txn.type}
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div className="text-center py-12">
                <WalletIcon className="w-16 h-16 text-gray-300 mx-auto mb-4" />
                <p className="text-gray-600 font-medium">No transactions yet</p>
                <p className="text-sm text-gray-500 mt-1">
                  Your transaction history will appear here
                </p>
              </div>
            )}
          </div>
        </div>
      </div>
    </Layout>
  );
};

export default Wallet;