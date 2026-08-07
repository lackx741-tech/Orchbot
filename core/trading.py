import logging
from typing import Optional
from web3 import Web3
from web3.contract import Contract

from config.chains import Chain, ChainManager, CHAIN_IDS

logger = logging.getLogger(__name__)


class TradingEngine:
    def __init__(self, chain_manager: ChainManager):
        self.chain_manager = chain_manager

    def get_web3(self, chain: Chain) -> Optional[Web3]:
        return self.chain_manager.get_web3(chain)

    def is_connected(self, chain: Chain) -> bool:
        return self.chain_manager.is_connected(chain)

    async def execute_limit_order(
        self,
        chain: Chain,
        user_address: str,
        token_in: str,
        token_out: str,
        amount_in: float,
        router: Contract,
    ) -> Optional[str]:
        web3 = self.get_web3(chain)
        if not web3:
            logger.error(f"No Web3 connection for chain {chain}")
            return None

        try:
            # Build swap transaction
            # This is a simplified example - real implementation would need:
            # - Proper DEX router integration (Uniswap, SushiSwap, etc.)
            # - Slippage tolerance
            # - Deadline
            # - Approval handling for tokens

            nonce = web3.eth.get_transaction_count(user_address)
            gas_price = web3.eth.gas_price

            # Example swap call (adapt per DEX)
            # swap_exact_tokens_for_tokens = router.functions.swapExactETHForTokens(...)

            logger.info(
                f"Executing limit order: {amount_in} {token_in} -> {token_out} on {chain}"
            )
            return "tx_hash_placeholder"  # Replace with actual tx hash
        except Exception as e:
            logger.error(f"Failed to execute limit order: {e}")
            return None

    async def execute_dca_purchase(
        self,
        chain: Chain,
        user_address: str,
        token_in: str,
        token_out: str,
        amount: float,
        router: Contract,
    ) -> Optional[str]:
        web3 = self.get_web3(chain)
        if not web3:
            logger.error(f"No Web3 connection for chain {chain}")
            return None

        try:
            logger.info(
                f"Executing DCA purchase: {amount} {token_in} -> {token_out} on {chain}"
            )
            return "tx_hash_placeholder"  # Replace with actual tx hash
        except Exception as e:
            logger.error(f"Failed to execute DCA purchase: {e}")
            return None

    async def check_order_status(self, chain: Chain, tx_hash: str) -> dict:
        web3 = self.get_web3(chain)
        if not web3:
            return {"status": "error", "message": "No Web3 connection"}

        try:
            receipt = web3.eth.get_transaction_receipt(tx_hash)
            return {
                "status": "confirmed" if receipt.status == 1 else "failed",
                "block_number": receipt.blockNumber,
                "gas_used": receipt.gasUsed,
            }
        except Exception as e:
            return {"status": "pending", "message": str(e)}
