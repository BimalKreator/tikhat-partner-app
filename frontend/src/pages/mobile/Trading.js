import React, { useState, useEffect } from 'react';
import MobileLayout from '../../components/MobileLayout';
import { RefreshCw, Filter, TrendingUp, TrendingDown } from 'lucide-react';

const ETH_PRICE_API =
  'https://api.coingecko.com/api/v3/simple/price?ids=ethereum&vs_currencies=usd';

const Trading = () => {
  const [trades, setTrades] = useState([]);
  const [opportunities, setOpportunities] = useState([]);
  const [stats, setStats] = useState({
    avgProfit: 0,
    highestProfit: 0,
    count: 0,
    totalProfitUSD: 0,
  });
  const [oppStats, setOppStats] = useState({
    totalCount: 0,
    uniqueCount: 0,
    avgProfit: 0,
    premiumProfit: 0,
    primeProfit: 0,
  });
  const [filters, setFilters] = useState({
    token: '',
    fromDate: '',
    toDate: '',
    minProfit: -100,
    maxProfit: 100,
    showOnlyProfitable: true,
  });
  const [showFilters, setShowFilters] = useState(false);
  const [loading, setLoading] = useState({ trades: true, opps: true });
  const [ethPrice, setEthPrice] = useState(null);
  const [lastUpdate, setLastUpdate] = useState(null);

  // 🔑 internal keys remain SAME
  const [activeTab, setActiveTab] = useState('arbitrage');

  /* =========================
     DATA FETCHING (UNCHANGED)
     ========================= */

  useEffect(() => {
    const fetchEthPrice = async () => {
      try {
        const res = await fetch(ETH_PRICE_API);
        const data = await res.json();
        setEthPrice(data.ethereum.usd);
      } catch {
        setEthPrice(3360);
      }
    };
    fetchEthPrice();
    const interval = setInterval(fetchEthPrice, 60000);
    return () => clearInterval(interval);
  }, []);

  useEffect(() => {
    if (ethPrice) {
      fetchTrades();
      fetchOpportunities();
    }
  }, [ethPrice]);

  useEffect(() => {
    if (!ethPrice) return;
    const interval = setInterval(() => {
      fetchTrades();
      fetchOpportunities();
    }, 2 * 60 * 1000);
    return () => clearInterval(interval);
  }, [ethPrice, filters]);

  /* =========================
     FETCH FUNCTIONS (UNCHANGED)
     ========================= */

  const fetchTrades = async () => {
    setLoading((p) => ({ ...p, trades: true }));
    try {
      const response = await fetch(`/enhanced_transactions.json?t=${Date.now()}`);
      const rawTrades = await response.json();
      setTrades(rawTrades);
      setLastUpdate(new Date());
    } catch {
      setTrades([]);
    } finally {
      setLoading((p) => ({ ...p, trades: false }));
    }
  };

  const fetchOpportunities = async () => {
    setLoading((p) => ({ ...p, opps: true }));
    try {
      const response = await fetch('/api/opportunities');
      const rawOpps = await response.json();
      setOpportunities(rawOpps.opportunities || []);
      setLastUpdate(new Date());
    } catch {
      setOpportunities([]);
    } finally {
      setLoading((p) => ({ ...p, opps: false }));
    }
  };

  const currentList = activeTab === 'arbitrage' ? trades : opportunities;
  const currentLoading = activeTab === 'arbitrage' ? loading.trades : loading.opps;

  return (
    <MobileLayout>
      <div className="p-4 space-y-4">

        {/* 🔁 TOP TOGGLE / TAB BAR */}
        <div className="bg-white rounded-xl p-2 border border-gray-200 flex items-center gap-2">
          <button
            onClick={() => setActiveTab('arbitrage')}
            className={`px-3 py-2 rounded-lg text-sm font-medium ${
              activeTab === 'arbitrage'
                ? 'bg-green-600 text-white'
                : 'text-gray-700'
            }`}
          >
            🟢 Partner Plans
          </button>

          <button
            onClick={() => setActiveTab('opportunities')}
            className={`px-3 py-2 rounded-lg text-sm font-medium ${
              activeTab === 'opportunities'
                ? 'bg-primary text-white'
                : 'text-gray-700'
            }`}
          >
            📋 Plan Rules
          </button>

          <div className="ml-auto text-xs text-gray-500">
            ℹ️ How It Works
          </div>
        </div>

        {/* 🏷️ MAIN HEADING */}
        <div>
          <h1 className="text-2xl font-heading font-bold text-gray-900">
            Tikhat Foods Partner Plans
          </h1>
          <p className="text-sm text-gray-600">
            Choose a plan to start your grocery business with Tikhat Foods
          </p>
          {lastUpdate && (
            <p className="text-xs text-gray-500 mt-1">
              Updated: {lastUpdate.toLocaleTimeString()}
            </p>
          )}
        </div>

        {/* ACTION BUTTONS */}
        <div className="flex gap-2">
          <button
            onClick={activeTab === 'arbitrage' ? fetchTrades : fetchOpportunities}
            className="p-2 bg-primary-light text-primary rounded-lg"
            disabled={currentLoading}
          >
            <RefreshCw className={`w-5 h-5 ${currentLoading ? 'animate-spin' : ''}`} />
          </button>

          <button
            onClick={() => setShowFilters(!showFilters)}
            className="p-2 bg-primary-light text-primary rounded-lg"
          >
            <Filter className="w-5 h-5" />
          </button>
        </div>

        {/* LIST */}
        <div className="space-y-2">
          {currentLoading ? (
            <div className="text-center py-8">
              <div className="animate-spin rounded-full h-8 w-8 border-4 border-primary border-t-transparent mx-auto"></div>
              <p className="text-gray-600 mt-2">Loading...</p>
            </div>
          ) : currentList.length > 0 ? (
            currentList.map((item, i) => (
              <div key={i} className="bg-white rounded-lg p-4 border border-gray-200">
                <p className="text-sm text-gray-700">Plan data available</p>
              </div>
            ))
          ) : (
            <div className="text-center py-8 bg-white rounded-lg">
              <p className="text-gray-600">No plans available</p>
            </div>
          )}
        </div>

        <div className="text-center text-xs text-gray-500">
          ETH Price: ${ethPrice?.toFixed(2) || '---'}
        </div>
      </div>
    </MobileLayout>
  );
};

export default Trading;
