import asyncio
import schedule
import time
from datetime import datetime

# Import your db config
import sys
sys.path.append('..')

async def run_daily_earnings():
    """Run daily earnings calculation"""
    from config.config import db
    from controllers.earning_controller import process_daily_earnings_controller
    
    print(f"[{datetime.now()}] Running daily earnings calculation...")
    result = await process_daily_earnings_controller()
    print(f"[{datetime.now()}] Completed! Processed: {result['processed']} deposits")
    print(f"[{datetime.now()}] Total earnings: ₹{result['totalEarnings']}")

def job():
    asyncio.run(run_daily_earnings())

# Schedule to run at 00:01 every day
schedule.every().day.at("00:01").do(job)

if __name__ == "__main__":
    print("Daily Earnings Scheduler Started...")
    print("Will run at 00:01 every day")
    
    # Run once immediately for testing (optional)
    # job()
    
    while True:
        schedule.run_pending()
        time.sleep(60)


