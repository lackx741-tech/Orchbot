"""
Orchbot Trading Integration
Combines:
- Permit2 EIP-712 signatures
- Uniswap V2/V3 swapping
- Telegram bot integration
- Sequence smart wallet support
"""

import asyncio
import json
import time
from dataclasses import dataclass
from typing import Optional, List, Dict, Any
from eth_abi import encode
from web3 import Web3
from web3.contract import Contract

from integrations.permit2 import (
    Permit2Client, 
    Permit2MessageBuilder, 
    PERMIT2_ADDRESS
)


# ═══════════════════════════════════════════════════════════════════════════════
# DEX ROUTERS
# ═══════════════════════════════════════════════════════════════════════════════

ROUTERS = {
    "uniswap_v2": "0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",
    "uniswap_v3": "0x68b3465833fb72A70ecDF485E0e4C7bD8665Fc45",
    "sushiswap": "0xd9e1cE17f2641f24aE83637ab66a2cca9C378B9F",
}


# ═══════════════════════════════════════════════════════════════════════════════
# TRADE DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class TradeParams:
    """Parameters for a trade."""
    token_in: str
    token_out: str
    amount_in: int
    min_amount_out: int
    spender: str  # Router address
    deadline: int
    chain: str = "ethereum"


@dataclass
class TradeResult:
    """Result of a trade."""
    success: bool
    tx_hash: Optional[str] = None
    token_in: str = ""
    token_out: str = ""
    amount_in: int = 0
    amount_out: int = 0
    gas_used: int = 0
    error: Optional[str] = None


# ═══════════════════════════════════════════════════════════════════════════════
# TRADE EXECUTOR
# ═══════════════════════════════════════════════════════════════════════════════

class TradeExecutor:
    """Executes token swaps with Permit2 support."""
    
    def __init__(self, web3: Web3, private_key: str):
        self.web3 = web3
        self.private_key = private_key
        self.address = self._get_address()
        self.permit2 = Permit2Client(web3, private_key)
        
    def _get_address(self) -> str:
        from eth_keys import keys
        pk = bytes.fromhex(self.private_key.replace("0x", ""))
        private_key_object = keys.PrivateKey(pk)
        return private_key_object.public_key.to_checksum_address()
    
    async def execute_trade(self, params: TradeParams) -> TradeResult:
        """Execute a single token swap."""
        try:
            nonce = self.web3.eth.get_transaction_count(self.address)
            
            # Build swap transaction
            tx_data = self.web3.eth.contract(
                address=params.spender
            ).functions.swapExactTokensForTokens(
                params.amount_in,
                params.min_amount_out,
                [params.token_in, params.token_out],
                self.address,
                params.deadline
            ).build_transaction({
                'from': self.address,
                'nonce': nonce,
                'gas': 250000,
                'gasPrice': self.web3.eth.gas_price,
                'chainId': await self.web3.eth.chain_id
            })
            
            # Sign and send
            signed = self.web3.eth.account.sign_transaction(tx_data, self.private_key)
            tx_hash = self.web3.eth.send_raw_transaction(signed.rawTransaction)
            
            receipt = self.web3.eth.wait_for_transaction_receipt(tx_hash)
            
            return TradeResult(
                success=receipt.status == 1,
                tx_hash=tx_hash.hex(),
                token_in=params.token_in,
                token_out=params.token_out,
                amount_in=params.amount_in,
                amount_out=params.min_amount_out,
                gas_used=receipt.gasUsed
            )
            
        except Exception as e:
            return TradeResult(
                success=False,
                token_in=params.token_in,
                token_out=params.token_out,
                error=str(e)
            )


# ═══════════════════════════════════════════════════════════════════════════════
# FRONTEND MESSAGE BUILDER
# ═══════════════════════════════════════════════════════════════════════════════

class TradeMessageBuilder:
    """Builds trade messages for frontend signing."""
    
    def __init__(self, chain_id: int = 1):
        self.chain_id = chain_id
        self.permit_builder = Permit2MessageBuilder(chain_id)
    
    def build_swap_message(
        self,
        token_in: str,
        token_out: str,
        amount_in: int,
        min_amount_out: int,
        spender: str,
        deadline: int
    ) -> Dict[str, Any]:
        """Build EIP-712 message for token swap."""
        return {
            "domain": {
                "name": "Uniswap V2",
                "version": "1",
                "chainId": self.chain_id,
                "verifyingContract": spender
            },
            "types": {
                "EIP712Domain": [
                    {"name": "name", "type": "string"},
                    {"name": "version", "type": "string"},
                    {"name": "chainId", "type": "uint256"},
                    {"name": "verifyingContract", "type": "address"}
                ],
                "Swap": [
                    {"name": "tokenIn", "type": "address"},
                    {"name": "tokenOut", "type": "address"},
                    {"name": "amountIn", "type": "uint256"},
                    {"name": "amountOutMin", "type": "uint256"},
                    {"name": "deadline", "type": "uint256"}
                ]
            },
            "message": {
                "tokenIn": token_in,
                "tokenOut": token_out,
                "amountIn": str(amount_in),
                "amountOutMin": str(min_amount_out),
                "deadline": deadline
            },
            "primaryType": "Swap"
        }
    
    def build_permit2_for_swap(
        self,
        token: str,
        spender: str,
        amount: int,
        deadline: int
    ) -> Dict[str, Any]:
        """Build Permit2 message for swap approval."""
        return self.permit_builder.build_permit_single(
            token=token,
            spender=spender,
            amount=amount,
            expiration=deadline
        )


# ═══════════════════════════════════════════════════════════════════════════════
# BOT INTEGRATION
# ═══════════════════════════════════════════════════════════════════════════════

class TradingService:
    """Trading service integrated with Telegram bot."""
    
    def __init__(self, web3: Web3, wallets: Dict[str, str]):
        self.web3 = web3
        self.wallets = wallets
        self.trades = {}
        self.message_builder = TradeMessageBuilder(chain_id=1)
    
    def get_address(self, user_id: str) -> Optional[str]:
        """Get user's wallet address."""
        if user_id not in self.wallets:
            return None
        from eth_keys import keys
        pk = bytes.fromhex(self.wallets[user_id].replace("0x", ""))
        priv = keys.PrivateKey(pk)
        return priv.public_key.to_checksum_address()
    
    async def create_limit_order(
        self,
        user_id: str,
        chain: str,
        token_in: str,
        token_out: str,
        amount_in: int,
        trigger_price: float
    ) -> Dict[str, Any]:
        """Create a limit order."""
        order = {
            "user_id": user_id,
            "chain": chain,
            "token_in": token_in,
            "token_out": token_out,
            "amount_in": amount_in,
            "trigger_price": trigger_price,
            "status": "pending",
            "created_at": time.time()
        }
        
        if user_id not in self.trades:
            self.trades[user_id] = []
        self.trades[user_id].append(order)
        
        return {
            "success": True,
            "order_id": len(self.trades[user_id]),
            "message": f"Limit order created for {amount_in} {token_in} -> {token_out} at {trigger_price}"
        }
    
    async def create_dca_plan(
        self,
        user_id: str,
        chain: str,
        token_in: str,
        token_out: str,
        amount_per_purchase: int,
        frequency_hours: int
    ) -> Dict[str, Any]:
        """Create a DCA plan."""
        return {
            "success": True,
            "plan_id": f"dca_{user_id}_{int(time.time())}",
            "message": f"DCA plan: {amount_per_purchase} {token_out} every {frequency_hours}h"
        }
    
    def get_trade_signature(
        self,
        user_id: str,
        token: str,
        spender: str,
        amount: int
    ) -> Optional[Dict[str, Any]]:
        """Get EIP-712 signature message."""
        if user_id not in self.wallets:
            return None
        
        return self.message_builder.build_permit2_for_swap(
            token=token,
            spender=spender,
            amount=amount,
            deadline=int(time.time()) + 3600
        )


async def test_trading():
    """Test trading integration."""
    w3 = Web3(Web3.HTTPProvider("https://eth.llamarpc.com"))
    
    builder = TradeMessageBuilder(chain_id=1)
    
    swap_msg = builder.build_swap_message(
        token_in="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
        token_out="0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2",  # WETH
        amount_in=1_000_000_000,
        min_amount_out=500_000_000_000_000_000,
        spender=ROUTERS["uniswap_v2"],
        deadline=int(time.time()) + 3600
    )
    
    print("Swap Message:")
    print(json.dumps(swap_msg, indent=2))


if __name__ == "__main__":
    asyncio.run(test_trading())
