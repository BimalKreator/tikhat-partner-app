const { spawn } = require('child_process');
const fs = require('fs');
const path = require('path');



console.log('==================================');
console.log('Auto Transaction Updater Started');
console.log('==================================\n');
console.log('This service will run extractTransactionsEnhanced.js every 2 minutes');
console.log('Press Ctrl+C to stop\n');

const INTERVAL_MS = 2 * 60 * 1000; // 2 minutes
const SCRIPT_PATH = path.join(__dirname, 'extractTransactionsEnhanced.js');
const JSON_SOURCE = path.join(__dirname, 'enhanced_transactions.json');
const JSON_DEST = path.join(__dirname, 'public', 'enhanced_transactions.json');

let isRunning = false;
let runCount = 0;

function runExtractor() {
    if (isRunning) {
        console.log('[SKIP] Previous extraction still running...\n');
        return;
    }

    runCount++;
    const timestamp = new Date().toLocaleString();
    console.log(`\n[${timestamp}] Run #${runCount}: Starting extraction...`);

    isRunning = true;

    const child = spawn('node', [SCRIPT_PATH], {
        stdio: 'inherit',
        shell: true
    });

    child.on('close', (code) => {
        isRunning = false;

        if (code === 0) {
            console.log(`[${new Date().toLocaleString()}] ✓ Extraction completed successfully`);

            // Copy the updated JSON to public folder
            try {
                if (fs.existsSync(JSON_SOURCE)) {
                    fs.copyFileSync(JSON_SOURCE, JSON_DEST);
                    console.log(`[${new Date().toLocaleString()}] ✓ JSON file updated in public folder`);

                    const stats = fs.statSync(JSON_SOURCE);
                    const fileSizeKB = (stats.size / 1024).toFixed(2);
                    console.log(`[${new Date().toLocaleString()}] File size: ${fileSizeKB} KB`);
                } else {
                    console.error('Error: enhanced_transactions.json not found');
                }
            } catch (err) {
                console.error('Error copying JSON file:', err.message);
            }

            console.log(`[${new Date().toLocaleString()}] Next run in 2 minutes...\n`);
        } else {
            console.error(`[${new Date().toLocaleString()}] ✗ Extraction failed with code ${code}`);
            console.log(`[${new Date().toLocaleString()}] Will retry in 2 minutes...\n`);
        }
    });

    child.on('error', (err) => {
        isRunning = false;
        console.error(`[${new Date().toLocaleString()}] Error running extractor:`, err.message);
    });
}

// Run immediately on start
console.log('Running initial extraction...\n');
runExtractor();

// Then run every 2 minutes
const intervalId = setInterval(runExtractor, INTERVAL_MS);

// Handle graceful shutdown
process.on('SIGINT', () => {
    console.log('\n\nShutting down auto-updater...');
    clearInterval(intervalId);
    console.log('Auto-updater stopped.');
    process.exit(0);
});

process.on('SIGTERM', () => {
    console.log('\n\nShutting down auto-updater...');
    clearInterval(intervalId);
    console.log('Auto-updater stopped.');
    process.exit(0);
});

// Keep the process alive
console.log('Auto-updater is running. Stats:');
console.log('- Interval: 2 minutes');
console.log('- Script: extractTransactionsEnhanced.js');
console.log('- Output: public/enhanced_transactions.json');
console.log('\nMonitoring for updates...\n');
