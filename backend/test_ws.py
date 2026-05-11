import asyncio
import websockets

async def test():
    token = "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9.eyJ1c2VyX2lkIjoiM2E3ZmIxODAtMDRmZS00MjU2LTgxYzUtZmFiNmNiYTc2NDA3Iiwicm9sZSI6ImFkbWluIiwiZXhwIjoxNzczODM0NzM1LCJpYXQiOjE3NzEyNDI3MzV9.ibDoGMX-t3_ayfoIXd11xRdiyGxDvQtepsyCob7WPTw"
    async with websockets.connect(f"ws://localhost:8080/ws?token={token}") as ws:
        print("Connected!")
        await asyncio.sleep(2)
        print("Done sleeping, closing.")

if __name__ == "__main__":
    asyncio.run(test())
