"""
Permit2 Batch EIP-712 Signing Integration

Uniswap Permit2 allows token approvals and transfers in a single signature.
This module handles:
- EIP-712 domain typing
- PermitSingle / PermitBatch signatures
- Signature generation and verification
"""

import asyncio
import json
from dataclasses import dataclass, field
from typing import List, Optional, Dict, Any
from eth_abi import encode
from eth_hash.auto import keccak
from eth_keys import keys
from web3 import Web3
from web3.contract import Contract


# ═══════════════════════════════════════════════════════════════════════════════
# PERMIT2 CONSTANTS
# ═══════════════════════════════════════════════════════════════════════════════

PERMIT2_ADDRESS = "0x000000000022D473030F116dDEE9F6B43aC78BA"
PERMIT2_DOMAIN_SEPARATOR_TYPES = [
    "bytes32",
    "bytes32",
    "uint256",
    "bytes32",
]

PERMIT_SINGLE_TYPES = [
    "bytes32",      # domainSeparator
    "bytes32",      # permitSingle
    "uint256",      # nonce
    "uint256",      # deadline
]

PERMIT_BATCH_TYPES = [
    "bytes32",      # domainSeparator
    "bytes32",      # permitBatch
    "uint256",      # nonce
    "uint256",      # deadline
]

# EIP-712 type hashes
PERMIT_SINGLE_TYPEHASH = Web3.keccak(text="PermitSingle(address token,uint160 spender,uint256 amount,uint256 expiration)").hex()
PERMIT_BATCH_TYPEHASH = Web3.keccak(text="PermitBatch(address[] tokens,uint160 spender,uint256[] amounts,uint256 expiration)").hex()


# ═══════════════════════════════════════════════════════════════════════════════
# DATA STRUCTURES
# ═══════════════════════════════════════════════════════════════════════════════

@dataclass
class PermitSingle:
    """Single token permit."""
    token: str           # Contract address
    spender: str         # Who can spend
    amount: int          # Amount (wei for native, tokens for ERC20)
    expiration: int      # Unix timestamp

    def encode(self) -> bytes:
        return encode(
            ["bytes32", "address", "uint160", "uint256", "uint256"],
            [
                Web3.to_bytes(hexstr=PERMIT_SINGLE_TYPEHASH),
                Web3.to_checksum_address(self.token),
                int(self.spender, 16) if isinstance(self.spender, str) else self.spender,
                self.amount,
                self.expiration,
            ]
        )


@dataclass 
class PermitBatch:
    """Batch token permit."""
    tokens: List[str]    # Contract addresses
    spender: str         # Who can spend
    amounts: List[int]   # Amounts
    expiration: int      # Unix timestamp

    def encode(self) -> bytes:
        return encode(
            ["bytes32", "address[]", "uint160", "uint256[]", "uint256"],
            [
                Web3.to_bytes(hexstr=PERMIT_BATCH_TYPEHASH),
                [Web3.to_checksum_address(t) for t in self.tokens],
                int(self.spender, 16) if isinstance(self.spender, str) else self.spender,
                self.amounts,
                self.expiration,
            ]
        )


@dataclass
class SignatureData:
    """Signed permit data."""
    owner: str
    spender: str
    token: str
    amount: int
    expiration: int
    nonce: int
    deadline: int
    v: int
    r: bytes
    s: bytes

    def to_dict(self) -> Dict[str, Any]:
        return {
            "owner": self.owner,
            "spender": self.spender,
            "token": self.token,
            "amount": str(self.amount),
            "expiration": self.expiration,
            "nonce": self.nonce,
            "deadline": self.deadline,
            "v": self.v,
            "r": self.r.hex(),
            "s": self.s.hex(),
        }


# ═══════════════════════════════════════════════════════════════════════════════
# PERMIT2 CLIENT
# ═══════════════════════════════════════════════════════════════════════════════

class Permit2Client:
    """
    Client for generating Permit2 EIP-712 signatures.
    
    Usage:
        client = Permit2Client(web3, private_key)
        
        # Single permit
        sig = await client.sign_permit_single(
            token="0x...",
            spender="0x...", 
            amount=1_000_000_000,
            expiration=int(time.time()) + 3600
        )
        
        # Batch permit
        sig = await client.sign_permit_batch(
            tokens=["0x...", "0x..."],
            spender="0x...",
            amounts=[1_000_000, 2_000_000],
            expiration=int(time.time()) + 3600
        )
    """

    def __init__(self, web3: Web3, private_key: str):
        self.web3 = web3
        self.private_key = private_key
        self.address = self._get_address()
        
    def _get_address(self) -> str:
        """Derive address from private key."""
        pk = bytes.fromhex(self.private_key.replace("0x", ""))
        private_key_object = keys.PrivateKey(pk)
        return private_key_object.public_key.to_checksum_address()
    
    def _get_domain_separator(self, chain_id: int) -> bytes:
        """Build Permit2 domain separator."""
        return Web3.keccak(
            encode(
                PERMIT2_DOMAIN_SEPARATOR_TYPES,
                [
                    Web3.keccak(text="EIP712Domain(string name,string version,uint256 chainId,address verifyingContract)"),
                    Web3.keccak(text="Permit2"),
                    Web3.keccak(text="1"),
                    chain_id,
                    Web3.to_checksum_address(PERMIT2_ADDRESS),
                ]
            )
        )
    
    async def get_nonce(self, token: str, owner: str) -> int:
        """Get current nonce for token owner."""
        # This would call the Permit2 contract
        # nonceStored(address token, address owner) -> uint256
        # For now, return 0
        return 0

    def _hash_struct(self, domain_separator: bytes, struct_hash: bytes) -> bytes:
        """Hash the EIP-712 struct."""
        return Web3.keccak(
            b"\x19\x01" + domain_separator + struct_hash
        )

    def _sign(self, message_hash: bytes) -> tuple:
        """Sign a message hash and return v, r, s."""
        pk = bytes.fromhex(self.private_key.replace("0x", ""))
        private_key_object = keys.PrivateKey(pk)
        
        signature = private_key_object.sign_msg_hash(message_hash)
        
        # Handle EIP-1559 chain ID encoding
        v = signature.v
        if v == 27:
            v = 0
        elif v == 28:
            v = 1
            
        return v, signature.r, signature.s

    async def sign_permit_single(
        self,
        token: str,
        spender: str,
        amount: int,
        expiration: int,
        deadline: Optional[int] = None
    ) -> SignatureData:
        """
        Generate a Permit2 signature for a single token.
        
        Args:
            token: Token contract address
            spender: Address that can spend the tokens
            amount: Amount to permit
            expiration: When the permit expires (unix timestamp)
            deadline: When the EIP-712 signature expires
            
        Returns:
            SignatureData with the signature components
        """
        if deadline is None:
            deadline = expiration  # Same as expiration
        
        chain_id = await self.web3.eth.chain_id
        domain_separator = self._get_domain_separator(chain_id)
        nonce = await self.get_nonce(token, self.address)
        
        # Build permit struct
        permit_single = PermitSingle(
            token=token,
            spender=spender,
            amount=amount,
            expiration=expiration
        )
        
        # Encode struct
        struct_encoded = permit_single.encode()
        struct_hash = Web3.keccak(struct_encoded)
        
        # Build final hash
        message_hash = Web3.keccak(
            encode(
                ["bytes2", "bytes32", "bytes32", "uint256", "uint256"],
                [
                    b"\x19\x01",
                    domain_separator,
                    struct_hash,
                    nonce,
                    deadline
                ]
            )
        )
        
        # Sign
        v, r, s = self._sign(message_hash)
        
        return SignatureData(
            owner=self.address,
            spender=spender,
            token=token,
            amount=amount,
            expiration=expiration,
            nonce=nonce,
            deadline=deadline,
            v=v,
            r=r,
            s=s
        )

    async def sign_permit_batch(
        self,
        tokens: List[str],
        spender: str,
        amounts: List[int],
        expiration: int,
        deadline: Optional[int] = None
    ) -> SignatureData:
        """
        Generate a Permit2 signature for batch tokens.
        
        Args:
            tokens: List of token contract addresses
            spender: Address that can spend the tokens
            amounts: List of amounts for each token
            expiration: When the permit expires
            deadline: EIP-712 signature deadline
            
        Returns:
            SignatureData with the signature components
        """
        if deadline is None:
            deadline = expiration
            
        if len(tokens) != len(amounts):
            raise ValueError("Tokens and amounts must have same length")
        
        chain_id = await self.web3.eth.chain_id
        domain_separator = self._get_domain_separator(chain_id)
        nonce = await self.get_nonce(tokens[0], self.address)  # Use first token's nonce
        
        # Build permit batch struct
        permit_batch = PermitBatch(
            tokens=tokens,
            spender=spender,
            amounts=amounts,
            expiration=expiration
        )
        
        # Encode struct
        struct_encoded = permit_batch.encode()
        struct_hash = Web3.keccak(struct_encoded)
        
        # Build final hash
        message_hash = Web3.keccak(
            encode(
                ["bytes2", "bytes32", "bytes32", "uint256", "uint256"],
                [
                    b"\x19\x01",
                    domain_separator,
                    struct_hash,
                    nonce,
                    deadline
                ]
            )
        )
        
        # Sign
        v, r, s = self._sign(message_hash)
        
        return SignatureData(
            owner=self.address,
            spender=spender,
            token=",".join(tokens),  # Store all tokens
            amount=sum(amounts),     # Store total
            expiration=expiration,
            nonce=nonce,
            deadline=deadline,
            v=v,
            r=r,
            s=s
        )

    def encode_permit_single_data(
        self,
        sig: SignatureData
    ) -> tuple:
        """
        Encode the permit data for smart contract call.
        
        Returns tuple: (owner, token, spender, amount, expiration, v, r, s)
        """
        return (
            sig.owner,
            sig.token,
            sig.spender,
            sig.amount,
            sig.expiration,
            sig.v,
            sig.r,
            sig.s
        )


# ═══════════════════════════════════════════════════════════════════════════════
# PERMIT2 PERMIT BUILDER (for frontend signing)
# ═══════════════════════════════════════════════════════════════════════════════

class Permit2MessageBuilder:
    """
    Builds EIP-712 messages for frontend wallets to sign.
    
    Usage for MetaMask/WalletConnect:
        builder = Permit2MessageBuilder(chain_id=1)
        
        message = builder.build_permit_single(
            token="0x...",
            spender="0x...",
            amount=1_000_000,
            expiration=expiration
        )
        
        # Frontend signs message
        # signature = await wallet.signTypedData(message)
    """

    def __init__(self, chain_id: int):
        self.chain_id = chain_id
        
        # Types definition
        self.domain_types = {
            "EIP712Domain": [
                {"name": "name", "type": "string"},
                {"name": "version", "type": "string"},
                {"name": "chainId", "type": "uint256"},
                {"name": "verifyingContract", "type": "address"}
            ]
        }
        
        self.permit_single_types = {
            "PermitSingle": [
                {"name": "token", "type": "address"},
                {"name": "spender", "type": "address"},
                {"name": "amount", "type": "uint256"},
                {"name": "expiration", "type": "uint256"}
            ]
        }
        
        self.permit_batch_types = {
            "PermitBatch": [
                {"name": "tokens", "type": "address[]"},
                {"name": "spender", "type": "address"},
                {"name": "amounts", "type": "uint256[]"},
                {"name": "expiration", "type": "uint256"}
            ]
        }

    def build_permit_single(
        self,
        token: str,
        spender: str,
        amount: int,
        expiration: int,
        nonce: int = 0
    ) -> Dict[str, Any]:
        """Build EIP-712 message for single permit."""
        return {
            "domain": {
                "name": "Permit2",
                "version": "1",
                "chainId": self.chain_id,
                "verifyingContract": PERMIT2_ADDRESS
            },
            "types": {
                **self.domain_types,
                **self.permit_single_types
            },
            "message": {
                "token": token,
                "spender": spender,
                "amount": str(amount),
                "expiration": expiration
            },
            "primaryType": "PermitSingle"
        }

    def build_permit_batch(
        self,
        tokens: List[str],
        spender: str,
        amounts: List[int],
        expiration: int,
        nonce: int = 0
    ) -> Dict[str, Any]:
        """Build EIP-712 message for batch permit."""
        return {
            "domain": {
                "name": "Permit2",
                "version": "1",
                "chainId": self.chain_id,
                "verifyingContract": PERMIT2_ADDRESS
            },
            "types": {
                **self.domain_types,
                **self.permit_batch_types
            },
            "message": {
                "tokens": tokens,
                "spender": spender,
                "amounts": [str(a) for a in amounts],
                "expiration": expiration
            },
            "primaryType": "PermitBatch"
        }

    def to_json(self, message: Dict[str, Any]) -> str:
        """Convert message to JSON string for signing."""
        return json.dumps(message, separators=(',', ':'))


# ═══════════════════════════════════════════════════════════════════════════════
# HELPER FUNCTIONS
# ═══════════════════════════════════════════════════════════════════════════════

def split_signature(signature: bytes) -> tuple:
    """Split a 65-byte signature into v, r, s."""
    if len(signature) != 65:
        raise ValueError("Invalid signature length")
    
    v = signature[64]
    if v not in (27, 28):
        v += 27  # Handle EIP-155 style v
    
    r = signature[:32]
    s = signature[32:64]
    
    return v, r, s


def join_signature(v: int, r: bytes, s: bytes) -> bytes:
    """Join v, r, s into a 65-byte signature."""
    if v in (27, 28):
        v = v - 27  # Normalize to 0/1
    
    return r + s + bytes([v])


# ═══════════════════════════════════════════════════════════════════════════════
# EXAMPLE USAGE
# ═══════════════════════════════════════════════════════════════════════════════

async def main():
    """Example: Generate permit2 signature."""
    from web3 import Web3
    
    # Connect to Ethereum
    w3 = Web3(Web3.HTTPProvider("https://eth.llamarpc.com"))
    
    # Initialize client with private key
    client = Permit2Client(
        web3=w3,
        private_key="0x" + "00" * 32  # Replace with actual key
    )
    
    print(f"Address: {client.address}")
    
    # Build message for frontend signing
    builder = Permit2MessageBuilder(chain_id=1)
    
    message = builder.build_permit_single(
        token="0xA0b86991c6218b36c1d19D4a2e9Eb0cE3606eB48",  # USDC
        spender="0x7a250d5630B4cF539739dF2C5dAcb4c659F2488D",  # Uniswap V2 Router
        amount=1_000_000_000,  # 1000 USDC (6 decimals)
        expiration=int(asyncio.get_event_loop().time()) + 3600
    )
    
    print("EIP-712 Message:")
    print(json.dumps(message, indent=2))
    
    # For backend signing (if needed)
    # sig = await client.sign_permit_single(
    #     token=message["message"]["token"],
    #     spender=message["message"]["spender"],
    #     amount=int(message["message"]["amount"]),
    #     expiration=message["message"]["expiration"]
    # )
    # print(f"Signature: {sig.r.hex()}{sig.s.hex()}{sig.v.hex()}")


if __name__ == "__main__":
    asyncio.run(main())
