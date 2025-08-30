# app/core/blockchain.py
"""
Blockchain integration for domain reseller application.
Implements Web3 features for NFT domains and cryptocurrency payments.
"""

import hashlib
import json
import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional, Union
from dataclasses import dataclass, asdict
from enum import Enum
import time
import requests

try:
    from web3 import Web3
    from eth_account import Account
    WEB3_AVAILABLE = True
except ImportError:
    WEB3_AVAILABLE = False

try:
    import bitcoin
    BITCOIN_AVAILABLE = True
except ImportError:
    BITCOIN_AVAILABLE = False

class BlockchainNetwork(Enum):
    """Supported blockchain networks."""
    ETHEREUM = "ethereum"
    POLYGON = "polygon"
    BINANCE_SMART_CHAIN = "bsc"
    ARBITRUM = "arbitrum"
    OPTIMISM = "optimism"

class CryptocurrencyType(Enum):
    """Supported cryptocurrency types."""
    ETHEREUM = "ETH"
    BITCOIN = "BTC"
    USDC = "USDC"
    USDT = "USDT"
    MATIC = "MATIC"
    BNB = "BNB"

class TransactionStatus(Enum):
    """Transaction status types."""
    PENDING = "pending"
    CONFIRMED = "confirmed"
    FAILED = "failed"
    CANCELLED = "cancelled"

@dataclass
class NFTMetadata:
    """NFT metadata structure."""
    name: str
    description: str
    image: str
    domain: str
    attributes: List[Dict[str, Any]]
    external_url: Optional[str] = None
    animation_url: Optional[str] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'name': self.name,
            'description': self.description,
            'image': self.image,
            'domain': self.domain,
            'attributes': self.attributes,
            'external_url': self.external_url,
            'animation_url': self.animation_url
        }

@dataclass
class CryptoPayment:
    """Cryptocurrency payment structure."""
    payment_id: str
    from_address: str
    to_address: str
    amount: float
    currency: CryptocurrencyType
    network: BlockchainNetwork
    transaction_hash: Optional[str]
    status: TransactionStatus
    created_at: datetime
    confirmed_at: Optional[datetime]
    gas_fee: Optional[float] = None
    
    def to_dict(self) -> Dict[str, Any]:
        return {
            'payment_id': self.payment_id,
            'from_address': self.from_address,
            'to_address': self.to_address,
            'amount': self.amount,
            'currency': self.currency.value,
            'network': self.network.value,
            'transaction_hash': self.transaction_hash,
            'status': self.status.value,
            'created_at': self.created_at.isoformat(),
            'confirmed_at': self.confirmed_at.isoformat() if self.confirmed_at else None,
            'gas_fee': self.gas_fee
        }

class Web3Manager:
    """Web3 blockchain interaction manager."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.networks = {}
        self.logger = logging.getLogger('blockchain.web3')
        
        # Initialize network connections
        self._initialize_networks()
    
    def _initialize_networks(self):
        """Initialize blockchain network connections."""
        if not WEB3_AVAILABLE:
            self.logger.warning("Web3 not available. Install with: pip install web3")
            return
        
        network_configs = {
            BlockchainNetwork.ETHEREUM: {
                'rpc_url': self.config.get('ethereum_rpc', 'https://mainnet.infura.io/v3/YOUR_PROJECT_ID'),
                'chain_id': 1
            },
            BlockchainNetwork.POLYGON: {
                'rpc_url': self.config.get('polygon_rpc', 'https://polygon-rpc.com'),
                'chain_id': 137
            },
            BlockchainNetwork.BINANCE_SMART_CHAIN: {
                'rpc_url': self.config.get('bsc_rpc', 'https://bsc-dataseed.binance.org'),
                'chain_id': 56
            }
        }
        
        for network, config in network_configs.items():
            try:
                w3 = Web3(Web3.HTTPProvider(config['rpc_url']))
                if w3.is_connected():
                    self.networks[network] = {
                        'web3': w3,
                        'chain_id': config['chain_id']
                    }
                    self.logger.info(f"Connected to {network.value} network")
                else:
                    self.logger.warning(f"Failed to connect to {network.value} network")
            except Exception as e:
                self.logger.error(f"Error connecting to {network.value}: {e}")
    
    def create_wallet(self) -> Dict[str, str]:
        """Create a new cryptocurrency wallet."""
        if not WEB3_AVAILABLE:
            return {'error': 'Web3 not available'}
        
        try:
            account = Account.create()
            
            return {
                'address': account.address,
                'private_key': account.key.hex(),
                'created_at': datetime.utcnow().isoformat()
            }
        except Exception as e:
            self.logger.error(f"Wallet creation failed: {e}")
            return {'error': str(e)}
    
    def get_balance(self, address: str, network: BlockchainNetwork, 
                   token_contract: str = None) -> Dict[str, Any]:
        """Get wallet balance for native currency or token."""
        if network not in self.networks:
            return {'error': f'Network {network.value} not available'}
        
        try:
            w3 = self.networks[network]['web3']
            
            if token_contract:
                # Get token balance (ERC-20)
                contract_abi = [
                    {
                        "constant": True,
                        "inputs": [{"name": "_owner", "type": "address"}],
                        "name": "balanceOf",
                        "outputs": [{"name": "balance", "type": "uint256"}],
                        "type": "function"
                    },
                    {
                        "constant": True,
                        "inputs": [],
                        "name": "decimals",
                        "outputs": [{"name": "", "type": "uint8"}],
                        "type": "function"
                    }
                ]
                
                contract = w3.eth.contract(address=token_contract, abi=contract_abi)
                balance_wei = contract.functions.balanceOf(address).call()
                decimals = contract.functions.decimals().call()
                balance = balance_wei / (10 ** decimals)
            else:
                # Get native currency balance
                balance_wei = w3.eth.get_balance(address)
                balance = w3.from_wei(balance_wei, 'ether')
            
            return {
                'address': address,
                'balance': float(balance),
                'network': network.value,
                'token_contract': token_contract,
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Balance check failed: {e}")
            return {'error': str(e)}
    
    def send_transaction(self, from_address: str, private_key: str, to_address: str,
                        amount: float, network: BlockchainNetwork,
                        token_contract: str = None) -> Dict[str, Any]:
        """Send cryptocurrency transaction."""
        if network not in self.networks:
            return {'error': f'Network {network.value} not available'}
        
        try:
            w3 = self.networks[network]['web3']
            account = Account.from_key(private_key)
            
            if token_contract:
                # Send token transaction
                contract_abi = [
                    {
                        "constant": False,
                        "inputs": [
                            {"name": "_to", "type": "address"},
                            {"name": "_value", "type": "uint256"}
                        ],
                        "name": "transfer",
                        "outputs": [{"name": "", "type": "bool"}],
                        "type": "function"
                    },
                    {
                        "constant": True,
                        "inputs": [],
                        "name": "decimals",
                        "outputs": [{"name": "", "type": "uint8"}],
                        "type": "function"
                    }
                ]
                
                contract = w3.eth.contract(address=token_contract, abi=contract_abi)
                decimals = contract.functions.decimals().call()
                amount_wei = int(amount * (10 ** decimals))
                
                transaction = contract.functions.transfer(to_address, amount_wei).build_transaction({
                    'from': from_address,
                    'gas': 100000,
                    'gasPrice': w3.to_wei('20', 'gwei'),
                    'nonce': w3.eth.get_transaction_count(from_address)
                })
            else:
                # Send native currency transaction
                transaction = {
                    'to': to_address,
                    'value': w3.to_wei(amount, 'ether'),
                    'gas': 21000,
                    'gasPrice': w3.to_wei('20', 'gwei'),
                    'nonce': w3.eth.get_transaction_count(from_address)
                }
            
            # Sign and send transaction
            signed_txn = w3.eth.account.sign_transaction(transaction, private_key)
            tx_hash = w3.eth.send_raw_transaction(signed_txn.rawTransaction)
            
            return {
                'transaction_hash': tx_hash.hex(),
                'from_address': from_address,
                'to_address': to_address,
                'amount': amount,
                'network': network.value,
                'status': 'pending',
                'timestamp': datetime.utcnow().isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Transaction failed: {e}")
            return {'error': str(e)}
    
    def get_transaction_status(self, tx_hash: str, network: BlockchainNetwork) -> Dict[str, Any]:
        """Get transaction status and details."""
        if network not in self.networks:
            return {'error': f'Network {network.value} not available'}
        
        try:
            w3 = self.networks[network]['web3']
            
            # Get transaction receipt
            try:
                receipt = w3.eth.get_transaction_receipt(tx_hash)
                status = 'confirmed' if receipt.status == 1 else 'failed'
                
                # Get transaction details
                tx = w3.eth.get_transaction(tx_hash)
                
                return {
                    'transaction_hash': tx_hash,
                    'status': status,
                    'block_number': receipt.blockNumber,
                    'gas_used': receipt.gasUsed,
                    'from_address': tx['from'],
                    'to_address': tx['to'],
                    'value': float(w3.from_wei(tx['value'], 'ether')),
                    'network': network.value,
                    'confirmed_at': datetime.utcnow().isoformat()
                }
                
            except Exception:
                # Transaction not yet mined
                return {
                    'transaction_hash': tx_hash,
                    'status': 'pending',
                    'network': network.value,
                    'checked_at': datetime.utcnow().isoformat()
                }
                
        except Exception as e:
            self.logger.error(f"Transaction status check failed: {e}")
            return {'error': str(e)}

class NFTManager:
    """NFT management for domain tokenization."""
    
    def __init__(self, web3_manager: Web3Manager):
        self.web3_manager = web3_manager
        self.logger = logging.getLogger('blockchain.nft')
    
    def create_domain_nft_metadata(self, domain: str, valuation: Dict[str, Any],
                                  analytics: Dict[str, Any]) -> NFTMetadata:
        """Create NFT metadata for a domain."""
        attributes = [
            {'trait_type': 'Domain', 'value': domain},
            {'trait_type': 'TLD', 'value': domain.split('.')[-1].upper()},
            {'trait_type': 'Length', 'value': len(domain.split('.')[0])},
            {'trait_type': 'Estimated Value', 'value': f"${valuation.get('predicted_price', 0):,.2f}"},
            {'trait_type': 'Domain Rating', 'value': valuation.get('dr', 0)},
            {'trait_type': 'Domain Authority', 'value': valuation.get('da', 0)},
            {'trait_type': 'Niche', 'value': valuation.get('niche_tag', 'General')},
            {'trait_type': 'Business Model', 'value': valuation.get('business_model', 'Unknown')},
            {'trait_type': 'Risk Level', 'value': analytics.get('risk_level', 'Unknown')},
            {'trait_type': 'ROI Potential', 'value': f"{analytics.get('roi_potential', 0):.1f}%"}
        ]
        
        # Add brandability score if available
        if 'brandability_score' in analytics:
            attributes.append({
                'trait_type': 'Brandability Score',
                'value': f"{analytics['brandability_score']:.2f}"
            })
        
        return NFTMetadata(
            name=f"{domain} - Premium Domain NFT",
            description=f"Premium domain {domain} tokenized as NFT. "
                       f"Estimated value: ${valuation.get('predicted_price', 0):,.2f}. "
                       f"Domain Rating: {valuation.get('dr', 0)}. "
                       f"Perfect for {valuation.get('niche_tag', 'various')} businesses.",
            image=f"https://api.domainreseller.com/nft/image/{domain}",
            domain=domain,
            attributes=attributes,
            external_url=f"https://domainreseller.com/domains/{domain}"
        )
    
    def mint_domain_nft(self, domain: str, owner_address: str, metadata: NFTMetadata,
                       network: BlockchainNetwork = BlockchainNetwork.POLYGON) -> Dict[str, Any]:
        """Mint NFT for a domain (placeholder implementation)."""
        # This would interact with an actual NFT smart contract
        # For now, return a mock response
        
        token_id = int(hashlib.sha256(domain.encode()).hexdigest()[:8], 16)
        
        return {
            'success': True,
            'token_id': token_id,
            'contract_address': '0x1234567890123456789012345678901234567890',  # Mock contract
            'owner_address': owner_address,
            'metadata': metadata.to_dict(),
            'network': network.value,
            'minted_at': datetime.utcnow().isoformat(),
            'transaction_hash': f"0x{''.join([f'{ord(c):02x}' for c in domain[:32]])}"  # Mock hash
        }
    
    def transfer_domain_nft(self, token_id: int, from_address: str, to_address: str,
                           network: BlockchainNetwork = BlockchainNetwork.POLYGON) -> Dict[str, Any]:
        """Transfer domain NFT to new owner."""
        # Mock implementation
        return {
            'success': True,
            'token_id': token_id,
            'from_address': from_address,
            'to_address': to_address,
            'network': network.value,
            'transferred_at': datetime.utcnow().isoformat(),
            'transaction_hash': f"0x{''.join([f'{i:02x}' for i in range(32)])}"  # Mock hash
        }

class CryptoPaymentProcessor:
    """Cryptocurrency payment processing."""
    
    def __init__(self, web3_manager: Web3Manager):
        self.web3_manager = web3_manager
        self.logger = logging.getLogger('blockchain.payments')
        self.pending_payments = {}
    
    def create_payment_request(self, amount: float, currency: CryptocurrencyType,
                             network: BlockchainNetwork, recipient_address: str) -> Dict[str, Any]:
        """Create cryptocurrency payment request."""
        payment_id = f"pay_{int(time.time())}_{hash(recipient_address) % 10000}"
        
        payment = CryptoPayment(
            payment_id=payment_id,
            from_address="",  # Will be filled when payment is made
            to_address=recipient_address,
            amount=amount,
            currency=currency,
            network=network,
            transaction_hash=None,
            status=TransactionStatus.PENDING,
            created_at=datetime.utcnow()
        )
        
        self.pending_payments[payment_id] = payment
        
        return {
            'payment_id': payment_id,
            'amount': amount,
            'currency': currency.value,
            'network': network.value,
            'recipient_address': recipient_address,
            'qr_code_data': f"{currency.value}:{recipient_address}?amount={amount}",
            'expires_at': (datetime.utcnow() + timedelta(hours=24)).isoformat()
        }
    
    def process_payment(self, payment_id: str, transaction_hash: str) -> Dict[str, Any]:
        """Process cryptocurrency payment."""
        if payment_id not in self.pending_payments:
            return {'error': 'Payment not found'}
        
        payment = self.pending_payments[payment_id]
        
        # Verify transaction on blockchain
        tx_status = self.web3_manager.get_transaction_status(transaction_hash, payment.network)
        
        if 'error' in tx_status:
            return {'error': f'Transaction verification failed: {tx_status["error"]}'}
        
        # Update payment status
        payment.transaction_hash = transaction_hash
        payment.from_address = tx_status.get('from_address', '')
        
        if tx_status['status'] == 'confirmed':
            payment.status = TransactionStatus.CONFIRMED
            payment.confirmed_at = datetime.utcnow()
        elif tx_status['status'] == 'failed':
            payment.status = TransactionStatus.FAILED
        
        return {
            'payment_id': payment_id,
            'status': payment.status.value,
            'transaction_hash': transaction_hash,
            'amount_received': tx_status.get('value', 0),
            'confirmed_at': payment.confirmed_at.isoformat() if payment.confirmed_at else None
        }
    
    def get_payment_status(self, payment_id: str) -> Dict[str, Any]:
        """Get payment status."""
        if payment_id not in self.pending_payments:
            return {'error': 'Payment not found'}
        
        payment = self.pending_payments[payment_id]
        return payment.to_dict()

class BlockchainManager:
    """Main blockchain integration manager."""
    
    def __init__(self, config: Dict[str, Any] = None):
        self.config = config or {}
        self.web3_manager = Web3Manager(config)
        self.nft_manager = NFTManager(self.web3_manager)
        self.payment_processor = CryptoPaymentProcessor(self.web3_manager)
        self.logger = logging.getLogger('blockchain.manager')
    
    def is_available(self) -> bool:
        """Check if blockchain features are available."""
        return WEB3_AVAILABLE and len(self.web3_manager.networks) > 0
    
    def get_supported_networks(self) -> List[str]:
        """Get list of supported blockchain networks."""
        return [network.value for network in self.web3_manager.networks.keys()]
    
    def get_supported_currencies(self) -> List[str]:
        """Get list of supported cryptocurrencies."""
        return [currency.value for currency in CryptocurrencyType]
    
    def tokenize_domain(self, domain: str, owner_address: str, valuation: Dict[str, Any],
                       analytics: Dict[str, Any]) -> Dict[str, Any]:
        """Tokenize domain as NFT."""
        try:
            # Create NFT metadata
            metadata = self.nft_manager.create_domain_nft_metadata(domain, valuation, analytics)
            
            # Mint NFT
            result = self.nft_manager.mint_domain_nft(domain, owner_address, metadata)
            
            self.logger.info(f"Domain {domain} tokenized as NFT for {owner_address}")
            return result
            
        except Exception as e:
            self.logger.error(f"Domain tokenization failed: {e}")
            return {'success': False, 'error': str(e)}
    
    def create_crypto_payment(self, amount: float, currency: str, network: str) -> Dict[str, Any]:
        """Create cryptocurrency payment request."""
        try:
            currency_enum = CryptocurrencyType(currency)
            network_enum = BlockchainNetwork(network)
            
            # Use a default recipient address (in production, this would be configurable)
            recipient_address = self.config.get('payment_address', '0x1234567890123456789012345678901234567890')
            
            return self.payment_processor.create_payment_request(
                amount, currency_enum, network_enum, recipient_address
            )
            
        except ValueError as e:
            return {'error': f'Invalid currency or network: {e}'}
        except Exception as e:
            self.logger.error(f"Payment creation failed: {e}")
            return {'error': str(e)}
    
    def get_blockchain_stats(self) -> Dict[str, Any]:
        """Get blockchain integration statistics."""
        return {
            'blockchain_available': self.is_available(),
            'supported_networks': self.get_supported_networks(),
            'supported_currencies': self.get_supported_currencies(),
            'connected_networks': len(self.web3_manager.networks),
            'pending_payments': len(self.payment_processor.pending_payments)
        }

# Global blockchain manager instance
blockchain_manager = BlockchainManager()
