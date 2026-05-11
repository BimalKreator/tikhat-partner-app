from fastapi import APIRouter, Depends
from controllers.wallets_controller import get_wallet, transfer_wallet_balance_controller
from models.wallets_models import WalletResponse, TransferResponse, TransferRequest
from utils.utils import get_current_user  # Import your auth middleware
from typing import Dict

wallets_router = APIRouter(prefix="/api/wallets", tags=["WALLETS"])

wallets_router.get("/me", response_model=WalletResponse)(get_wallet)

@wallets_router.post("/transfer", response_model=TransferResponse)
async def transfer_balance(
    transfer_data: TransferRequest,
    current_user: Dict = Depends(get_current_user)
):
    """Transfer funds between wallet balances"""
    return await transfer_wallet_balance_controller(transfer_data, current_user)