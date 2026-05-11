import asyncio
from config.config import db

async def test():
    admins = await db.users.find({'role': 'admin'}).to_list(100)
    print(f"Found {len(admins)} admins.")
    for admin in admins:
        print(f"Admin id: {admin.get('id')}, Role: {admin.get('role')}")

if __name__ == "__main__":
    asyncio.run(test())
