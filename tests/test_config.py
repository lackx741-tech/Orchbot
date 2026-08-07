import pytest
from config.settings import Settings
from config.chains import Chain, ChainManager, CHAIN_IDS, CHAIN_NATIVE_TOKEN


class TestSettings:
    def test_default_values(self):
        settings = Settings()
        assert settings.database_url == "sqlite+aiosqlite:///./orchbot.db"
        assert settings.default_gas_limit == 210000
        assert settings.gas_price_multiplier == 1.1

    def test_chain_rpc_urls(self):
        settings = Settings()
        assert settings.ethereum_rpc_url == ""
        assert settings.arbitrum_rpc_url == ""


class TestChainConfig:
    def test_chain_ids(self):
        assert CHAIN_IDS[Chain.ETHEREUM] == 1
        assert CHAIN_IDS[Chain.ARBITRUM] == 42161
        assert CHAIN_IDS[Chain.POLYGON] == 137

    def test_native_tokens(self):
        assert CHAIN_NATIVE_TOKEN[Chain.ETHEREUM] == "ETH"
        assert CHAIN_NATIVE_TOKEN[Chain.POLYGON] == "MATIC"

    def test_chain_manager_empty(self):
        manager = ChainManager({})
        assert manager.get_web3(Chain.ETHEREUM) is None
        assert not manager.is_connected(Chain.ETHEREUM)
