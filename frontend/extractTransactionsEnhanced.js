const axios = require('axios');
const fs = require('fs');

// Configuration
const CONFIG = {
    CONTRACT_ADDRESS: '0x67Fb1df80b95697B190b4A9673A411BBd6d6C824',
    ETHERSCAN_API_KEY: 'YQSEHT4QAAJ563RTHTJKFTJ37HNKS692WZ',
    ETHERSCAN_API_URL: 'https://api.etherscan.io/v2/api',
    OUTPUT_FILE: 'public/enhanced_transactions.json',
    SUMMARY_FILE: 'arbitrage_summary.json'
};

// Known DEX contract addresses (expandable)
const DEX_ADDRESSES = {
    // Uniswap V2
    '0x7a250d5630b4cf539739df2c5dacb4c659f2488d': 'Uniswap V2 Router',
    '0x5c69bee701ef814a2b6a3edd4b1652cb9cc5aa6f': 'Uniswap V2 Factory',

    // Uniswap V3
    '0xe592427a0aece92de3edee1f18e0157c05861564': 'Uniswap V3 Router',
    '0x68b3465833fb72a70ecdf485e0e4c7bd8665fc45': 'Uniswap V3 Router 2',
    '0x1f9840a85d5af5bf1d1762f925bdaddc4201f984': 'Uniswap V3',

    // Sushiswap
    '0xd9e1ce17f2641f24ae83637ab66a2cca9c378b9f': 'Sushiswap Router',
    '0xc0aee478e3658e2610c5f7a4a2e1777ce9e4f2ac': 'Sushiswap Factory',

    // Curve
    '0x8301ae4fc9c624d1d396cbdaa1ed877821d7c511': 'Curve CRV/ETH Pool',

    // 1inch
    '0x1111111254eeb25477b68fb85ed929f73a960582': '1inch Router v5',
    '0x11111112542d85b3ef69ae05771c2dccff4faa26': '1inch Router v4',

    // Balancer
    '0xba12222222228d8ba445958a75a0704d566bf2c8': 'Balancer Vault',
};

// Known token addresses
const TOKEN_ADDRESSES = {
    '0xc02aaa39b223fe8d0a0e5c4f27ead9083c756cc2': 'WETH',
    '0x9f8f72aa9304c8b593d555f12ef6589cc3a579a2': 'MKR',
    '0xa0b86991c6218b36c1d19d4a2e9eb0ce3606eb48': 'USDC',
    '0xdac17f958d2ee523a2206206994597c13d831ec7': 'USDT',
    '0x6b175474e89094c44da98b954eedeac495271d0f': 'DAI',
};

// Delay function to avoid rate limiting
const delay = (ms) => new Promise(resolve => setTimeout(resolve, ms));

// Function to identify DEX from address
function identifyDEX(address) {
    const lowerAddress = address.toLowerCase();
    return DEX_ADDRESSES[lowerAddress] || null;
}

// Function to get token symbol from address
function getTokenSymbol(address) {
    const lowerAddress = address.toLowerCase();
    return TOKEN_ADDRESSES[lowerAddress] || 'UNKNOWN';
}

// Function to fetch transaction list for the contract
async function fetchTransactionList() {
    try {
        console.log('Fetching transaction list from Etherscan...');
        const response = await axios.get(CONFIG.ETHERSCAN_API_URL, {
            params: {
                chainid: 1,
                module: 'account',
                action: 'txlist',
                address: CONFIG.CONTRACT_ADDRESS,
                startblock: 0,
                endblock: 99999999,
                page: 1,
                offset: 1000,
                sort: 'desc',
                apikey: CONFIG.ETHERSCAN_API_KEY
            }
        });

        if (response.data.status === '1') {
            console.log(`Found ${response.data.result.length} transactions`);
            return response.data.result;
        } else {
            console.error('Error fetching transactions:', response.data.message);
            console.error('Full response:', JSON.stringify(response.data, null, 2));
            return [];
        }
    } catch (error) {
        console.error('Error fetching transaction list:', error.message);
        return [];
    }
}

// Function to fetch internal transactions
async function fetchInternalTransactions(txHash) {
    try {
        const response = await axios.get(CONFIG.ETHERSCAN_API_URL, {
            params: {
                chainid: 1,
                module: 'account',
                action: 'txlistinternal',
                txhash: txHash,
                apikey: CONFIG.ETHERSCAN_API_KEY
            }
        });

        if (response.data.status === '1') {
            return response.data.result;
        }
        return [];
    } catch (error) {
        console.error(`Error fetching internal transactions for ${txHash}:`, error.message);
        return [];
    }
}

// Function to fetch transaction receipt with logs
async function fetchTransactionReceipt(txHash) {
    try {
        const response = await axios.get(CONFIG.ETHERSCAN_API_URL, {
            params: {
                chainid: 1,
                module: 'proxy',
                action: 'eth_getTransactionReceipt',
                txhash: txHash,
                apikey: CONFIG.ETHERSCAN_API_KEY
            }
        });

        if (response.data.result) {
            return response.data.result;
        }
        return null;
    } catch (error) {
        console.error(`Error fetching receipt for ${txHash}:`, error.message);
        return null;
    }
}

// Function to fetch transaction details (for input data)
async function fetchTransactionByHash(txHash) {
    try {
        const response = await axios.get(CONFIG.ETHERSCAN_API_URL, {
            params: {
                chainid: 1,
                module: 'proxy',
                action: 'eth_getTransactionByHash',
                txhash: txHash,
                apikey: CONFIG.ETHERSCAN_API_KEY
            }
        });

        if (response.data.result) {
            return response.data.result;
        }
        return null;
    } catch (error) {
        console.error(`Error fetching transaction by hash ${txHash}:`, error.message);
        return null;
    }
}

// Function to analyze swap flow
function analyzeSwapFlow(tokenTransfers, contractAddress) {
    const flows = [];
    const contractAddr = contractAddress.toLowerCase();

    // Group transfers by direction (in/out of contract)
    const incoming = tokenTransfers.filter(t => t.to.toLowerCase() === contractAddr);
    const outgoing = tokenTransfers.filter(t => t.from.toLowerCase() === contractAddr);

    // Create flow description
    const flow = {
        steps: [],
        tokens: new Set(),
        dexes: new Set()
    };

    // Analyze each transfer
    tokenTransfers.forEach(transfer => {
        const isIncoming = transfer.to.toLowerCase() === contractAddr;
        const otherParty = isIncoming ? transfer.from : transfer.to;
        const dex = identifyDEX(otherParty);

        flow.steps.push({
            direction: isIncoming ? 'IN' : 'OUT',
            token: transfer.tokenSymbol,
            amount: transfer.value,
            from: transfer.from,
            to: transfer.to,
            dex: dex
        });

        flow.tokens.add(transfer.tokenSymbol);
        if (dex) flow.dexes.add(dex);
    });

    return {
        steps: flow.steps,
        tokensInvolved: Array.from(flow.tokens),
        dexesUsed: Array.from(flow.dexes),
        transferCount: tokenTransfers.length
    };
}

// Function to calculate profit/loss
function calculateProfit(tokenTransfers, txFee, contractAddress) {
    const contractAddr = contractAddress.toLowerCase();

    // Find WETH transfers
    const wethIn = tokenTransfers
        .filter(t => t.tokenSymbol === 'WETH' && t.to.toLowerCase() === contractAddr)
        .reduce((sum, t) => sum + parseFloat(t.value), 0);

    const wethOut = tokenTransfers
        .filter(t => t.tokenSymbol === 'WETH' && t.from.toLowerCase() === contractAddr)
        .reduce((sum, t) => sum + parseFloat(t.value), 0);

    const grossProfit = wethOut - wethIn;
    const netProfit = grossProfit - txFee;

    return {
        wethIn: wethIn.toFixed(18),
        wethOut: wethOut.toFixed(18),
        grossProfit: grossProfit.toFixed(18),
        transactionFee: txFee.toFixed(18),
        netProfit: netProfit.toFixed(18),
        profitPercentage: wethIn > 0 ? ((netProfit / wethIn) * 100).toFixed(4) : '0',
        isProfitable: netProfit > 0
    };
}

// Function to decode event logs
function decodeEventLogs(logs) {
    const decodedLogs = [];

    logs.forEach((log, index) => {
        const topics = log.topics || [];
        const data = log.data || '0x';

        // Identify event type by topic[0] (event signature hash)
        let eventType = 'Unknown';
        let decodedData = {};

        if (topics[0]) {
            // Transfer event: 0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef
            if (topics[0] === '0xddf252ad1be2c89b69c2b068fc378daa952ba7f163c4a11628f55a4df523b3ef') {
                eventType = 'Transfer';
                decodedData = {
                    from: topics[1] ? '0x' + topics[1].slice(26) : null,
                    to: topics[2] ? '0x' + topics[2].slice(26) : null,
                    value: data
                };
            }
            // Swap event (Uniswap V2): 0xd78ad95f...
            else if (topics[0] === '0xd78ad95fa46c994b6551d0da85fc275fe613ce37657fb8d5e3d130840159d822') {
                eventType = 'Swap (Uniswap V2)';
                decodedData = {
                    sender: topics[1] ? '0x' + topics[1].slice(26) : null,
                    to: topics[2] ? '0x' + topics[2].slice(26) : null,
                    data: data
                };
            }
            // Swap event (Uniswap V3): 0xc42079f9...
            else if (topics[0] === '0xc42079f94a6350d7e6235f29174924f928cc2ac818eb64fed8004e115fbcca67') {
                eventType = 'Swap (Uniswap V3)';
            }
        }

        decodedLogs.push({
            logIndex: parseInt(log.logIndex, 16),
            address: log.address,
            eventType,
            topics,
            data,
            decodedData
        });
    });

    return decodedLogs;
}

// Function to parse input data
function parseInputData(inputData) {
    if (!inputData || inputData === '0x') {
        return {
            methodId: null,
            parameters: null
        };
    }

    const methodId = inputData.slice(0, 10);
    const params = inputData.slice(10);

    return {
        methodId,
        parameterData: params,
        parameterLength: params.length / 2
    };
}

// Main enhanced parsing function
async function parseTransactionDetailsEnhanced(tx, tokenTransfers, receipt, internalTxs, txByHash) {
    const weiToEth = (wei) => (parseInt(wei) / 1e18).toFixed(18);
    const weiToGwei = (wei) => (parseInt(wei) / 1e9).toFixed(9);

    // Calculate transaction fee
    const gasUsed = receipt ? parseInt(receipt.gasUsed, 16) : parseInt(tx.gasUsed || 0);
    const gasPrice = parseInt(tx.gasPrice);
    const txFee = (gasUsed * gasPrice) / 1e18;

    // Format token transfers
    const formattedTransfers = tokenTransfers.map(transfer => ({
        from: transfer.from,
        to: transfer.to,
        tokenName: transfer.tokenName,
        tokenSymbol: transfer.tokenSymbol,
        value: (parseInt(transfer.value) / Math.pow(10, parseInt(transfer.tokenDecimal))).toString(),
        tokenDecimal: transfer.tokenDecimal,
        contractAddress: transfer.contractAddress,
        dex: identifyDEX(transfer.from) || identifyDEX(transfer.to)
    }));

    // Analyze swap flow
    const swapFlow = analyzeSwapFlow(formattedTransfers, CONFIG.CONTRACT_ADDRESS);

    // Calculate profit
    const profitAnalysis = calculateProfit(formattedTransfers, txFee, CONFIG.CONTRACT_ADDRESS);

    // Parse input data
    const inputDataDecoded = parseInputData(txByHash?.input);

    // Decode event logs
    const eventLogs = receipt?.logs ? decodeEventLogs(receipt.logs) : [];

    // Format internal transactions
    const formattedInternalTxs = internalTxs.map(itx => ({
        from: itx.from,
        to: itx.to,
        value: weiToEth(itx.value),
        type: itx.type,
        gas: itx.gas,
        gasUsed: itx.gasUsed
    }));

    return {
        // Basic transaction info
        transactionHash: tx.hash,
        status: tx.isError === '0' ? 'Success' : 'Failed',
        blockNumber: tx.blockNumber,
        timestamp: new Date(parseInt(tx.timeStamp) * 1000).toISOString(),
        from: tx.from,
        to: tx.to,

        // Value and fees
        value: weiToEth(tx.value),
        transactionFee: txFee.toFixed(18),
        gasUsed: gasUsed.toString(),
        gasPrice: weiToGwei(tx.gasPrice),

        // Profit analysis
        profitAnalysis,

        // Token transfers
        tokenTransfers: formattedTransfers,
        tokenTransferCount: formattedTransfers.length,

        // Swap flow analysis
        swapFlow,

        // Internal transactions
        internalTransactions: formattedInternalTxs,
        internalTransactionCount: formattedInternalTxs.length,

        // Input data
        inputData: {
            methodId: inputDataDecoded.methodId || tx.methodId,
            functionName: tx.functionName || 'Unknown',
            parameterData: inputDataDecoded.parameterData,
            fullInput: txByHash?.input
        },

        // Event logs
        eventLogs,
        eventLogCount: eventLogs.length,

        // Additional metadata
        confirmations: tx.confirmations,
        nonce: tx.nonce
    };
}

// Main extraction function
async function extractEnhancedTransactions() {
    console.log('Starting enhanced transaction extraction...\n');

    // Check if we have existing data
    let existingData = [];
    let startBlock = 0;

    if (fs.existsSync(CONFIG.OUTPUT_FILE)) {
        try {
            const fileContent = fs.readFileSync(CONFIG.OUTPUT_FILE, 'utf-8');
            existingData = JSON.parse(fileContent);

            if (existingData.length > 0) {
                // Get the highest block number from existing data
                const blockNumbers = existingData.map(tx => parseInt(tx.blockNumber));
                startBlock = Math.max(...blockNumbers);
                console.log(`Found ${existingData.length} existing transactions`);
                console.log(`Latest block in data: ${startBlock}`);
                console.log(`Will fetch transactions from block ${startBlock + 1}\n`);
            }
        } catch (err) {
            console.error('Error reading existing data:', err.message);
            console.log('Starting fresh extraction\n');
        }
    }

    // Step 1: Fetch all transactions
    const transactions = await fetchTransactionList();

    // Step 2: Filter successful transactions and only new ones
    const allSuccessfulTxs = transactions.filter(tx => tx.isError === '0');
    const successfulTxs = allSuccessfulTxs.filter(tx => parseInt(tx.blockNumber) > startBlock);

    console.log(`Found ${allSuccessfulTxs.length} total successful transactions`);
    console.log(`Found ${successfulTxs.length} new transactions since last update\n`);

    if (successfulTxs.length === 0) {
        console.log('No new transactions found. Data is up to date.');
        return existingData;
    }

    // Step 3: Get all token transfers
    console.log('Fetching token transfer data...');
    const allTokenTransfersResponse = await axios.get(CONFIG.ETHERSCAN_API_URL, {
        params: {
            chainid: 1,
            module: 'account',
            action: 'tokentx',
            address: CONFIG.CONTRACT_ADDRESS,
            startblock: 0,
            endblock: 99999999,
            sort: 'desc',
            apikey: CONFIG.ETHERSCAN_API_KEY
        }
    });

    const allTokenTransfers = allTokenTransfersResponse.data.status === '1'
        ? allTokenTransfersResponse.data.result
        : [];

    console.log(`Found ${allTokenTransfers.length} token transfers\n`);

    // Step 4: Process each transaction with enhanced details
    const enhancedTransactions = [];
    let totalProfit = 0;
    let profitableCount = 0;

    for (let i = 0; i < successfulTxs.length; i++) {
        const tx = successfulTxs[i];
        console.log(`Processing transaction ${i + 1}/${successfulTxs.length}: ${tx.hash}`);

        // Get token transfers for this transaction
        const txTokenTransfers = allTokenTransfers.filter(transfer => transfer.hash === tx.hash);

        // Fetch additional data
        await delay(250); // Rate limiting
        const [receipt, internalTxs, txByHash] = await Promise.all([
            fetchTransactionReceipt(tx.hash),
            fetchInternalTransactions(tx.hash),
            fetchTransactionByHash(tx.hash)
        ]);

        // Parse with enhanced details
        const details = await parseTransactionDetailsEnhanced(
            tx,
            txTokenTransfers,
            receipt,
            internalTxs,
            txByHash
        );

        enhancedTransactions.push(details);

        // Track profit stats
        if (details.profitAnalysis.isProfitable) {
            profitableCount++;
            totalProfit += parseFloat(details.profitAnalysis.netProfit);
        }

        console.log(`  - Status: ${details.status}`);
        console.log(`  - Net Profit: ${details.profitAnalysis.netProfit} WETH`);
        console.log(`  - Profitable: ${details.profitAnalysis.isProfitable ? 'YES' : 'NO'}`);
        console.log(`  - DEXes: ${details.swapFlow.dexesUsed.join(', ') || 'Unknown'}`);
        console.log(`  - Token Flow: ${details.swapFlow.tokensInvolved.join(' → ')}\n`);
    }

    // Step 5: Merge with existing data and save results
    console.log('Merging with existing data...');

    // Combine new transactions with existing ones (new first, sorted by block number descending)
    const allTransactions = [...enhancedTransactions, ...existingData];

    // Remove duplicates based on transaction hash
    const uniqueTransactions = Array.from(
        new Map(allTransactions.map(tx => [tx.transactionHash, tx])).values()
    );

    // Sort by block number descending (newest first)
    uniqueTransactions.sort((a, b) => parseInt(b.blockNumber) - parseInt(a.blockNumber));

    console.log(`Total transactions after merge: ${uniqueTransactions.length}`);
    console.log('Saving results to file...');

    fs.writeFileSync(
        CONFIG.OUTPUT_FILE,
        JSON.stringify(uniqueTransactions, null, 2),
        'utf-8'
    );

    // Create summary from all transactions
    const allProfitable = uniqueTransactions.filter(tx => tx.profitAnalysis.isProfitable);
    const allTotalProfit = uniqueTransactions.reduce((sum, tx) => sum + parseFloat(tx.profitAnalysis.netProfit), 0);

    const summary = {
        totalTransactions: uniqueTransactions.length,
        newTransactions: enhancedTransactions.length,
        profitableTransactions: allProfitable.length,
        unprofitableTransactions: uniqueTransactions.length - allProfitable.length,
        totalNetProfit: allTotalProfit.toFixed(18),
        averageProfit: (allTotalProfit / uniqueTransactions.length).toFixed(18),
        dateRange: {
            from: uniqueTransactions[uniqueTransactions.length - 1]?.timestamp,
            to: uniqueTransactions[0]?.timestamp
        },
        totalTokenTransfers: uniqueTransactions.reduce((sum, tx) => sum + tx.tokenTransferCount, 0),
        totalGasUsed: uniqueTransactions.reduce((sum, tx) => sum + parseInt(tx.gasUsed), 0),
        totalFeesPaid: uniqueTransactions.reduce((sum, tx) => sum + parseFloat(tx.transactionFee), 0).toFixed(18),
        uniqueDEXes: [...new Set(uniqueTransactions.flatMap(tx => tx.swapFlow.dexesUsed))],
        uniqueTokens: [...new Set(uniqueTransactions.flatMap(tx => tx.swapFlow.tokensInvolved))],
        lastUpdated: new Date().toISOString()
    };

    fs.writeFileSync(
        CONFIG.SUMMARY_FILE,
        JSON.stringify(summary, null, 2),
        'utf-8'
    );

    console.log(`\nCompleted!`);
    console.log(`New transactions extracted: ${enhancedTransactions.length}`);
    console.log(`Total transactions in database: ${uniqueTransactions.length}`);
    console.log(`Results saved to: ${CONFIG.OUTPUT_FILE}`);
    console.log(`Summary saved to: ${CONFIG.SUMMARY_FILE}`);

    // Print summary
    console.log('\n=== ENHANCED SUMMARY ===');
    console.log(`Total transactions: ${summary.totalTransactions}`);
    console.log(`New transactions this run: ${summary.newTransactions}`);
    console.log(`Profitable: ${summary.profitableTransactions} (${((summary.profitableTransactions/summary.totalTransactions)*100).toFixed(2)}%)`);
    console.log(`Unprofitable: ${summary.unprofitableTransactions}`);
    console.log(`Total net profit: ${summary.totalNetProfit} WETH`);
    console.log(`Average profit per trade: ${summary.averageProfit} WETH`);
    console.log(`Total fees paid: ${summary.totalFeesPaid} ETH`);
    console.log(`Unique DEXes used: ${summary.uniqueDEXes.join(', ') || 'Unknown'}`);
    console.log(`Tokens traded: ${summary.uniqueTokens.join(', ')}`);
    console.log(`Last updated: ${summary.lastUpdated}`);

    return uniqueTransactions;
}

// Run the extraction
if (require.main === module) {
    extractEnhancedTransactions()
        .then(() => {
            console.log('\nEnhanced extraction completed successfully!');
            process.exit(0);
        })
        .catch(error => {
            console.error('\nScript failed with error:', error);
            process.exit(1);
        });
}

module.exports = { extractEnhancedTransactions };
