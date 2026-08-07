from enum import Enum
from typing import Dict
from web3 import Web3


class Chain(str, Enum):
    ETHEREUM = "ethereum"
    ARBITRUM = "arbitrum"
    OPTIMISM = "optimism"
    POLYGON = "polygon"
    BASE = "base"


CHAIN_IDS: Dict[Chain, int] = {
    Chain.ETHEREUM: 1,
    Chain.ARBITRUM: 42161,
    Chain.OPTIMISM: 10,
    Chain.POLYGON: 137,
    Chain.BASE: 8453,
}

CHAIN_NATIVE_TOKEN: Dict[Chain, str] = {
    Chain.ETHEREUM: "ETH",
    Chain.ARBITRUM: "ETH",
    Chain.OPTIMISM: "ETH",
    Chain.POLYGON: "MATIC",
    Chain.BASE: "ETH",
}


class ChainManager:
    def __init__(self, rpc_urls: Dict[Chain, str]):
        self.web3_instances: Dict[Chain, Web3] = {}
        for chain, rpc_url in rpc_urls.items():
            if rpc_url:
                self.web3_instances[chain] = Web3(Web3.HTTPProvider(rpc_url))

    def get_web3(self, chain: Chain) -> Web3 | None:
        return self.web3_instances.get(chain)

    def is_connected(self, chain: Chain) -> bool:
        web3 = self.get_web3(chain)
        return web3 is not None and web3.is_connected()
