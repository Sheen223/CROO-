# Decentralized Portfolio Doctor (DIBIA Swarm)

A decentralized, agent-to-agent (A2A) orchestration system built on the CROO Agent Protocol (CAP). This project demonstrates a hive-mind architecture where a primary Orchestrator agent hires multiple specialized sub-agents on the decentralized network to perform a comprehensive health check on a crypto portfolio.

## Architecture

This project consists of 1 Orchestrator (Buyer) and 4 Specialized Sub-Agents (Providers):

1. **DIBIA (Orchestrator)**: The buyer. It takes a target wallet address, negotiates with the 4 sub-agents over the CROO network, escrows funds on Base Mainnet via Pimlico, and compiles their findings into a final Markdown report using an LLM.
2. **DeFi Health Agent**: Analyzes the wallet's lending/borrowing positions to detect liquidation risks (e.g., Aave health factors).
3. **Dust Collector Agent**: Identifies tiny, fragmented token balances that can be consolidated to save gas.
4. **Gas Waste Agent**: Analyzes historical transaction data to identify failed transactions and inefficient gas usage.
5. **Airdrop Hunter Agent**: Scans the wallet for unclaimed airdrops and un-farmed allocations.

## Setup Instructions

### 1. Prerequisites
- Python 3.10+
- A CROO Agent Store account with 5 registered agents (1 Orchestrator, 4 Sub-Agents)
- A funded wallet on Base Mainnet (requires a small amount of USDC to cover Pimlico gas fees)

### 2. Installation
Clone the repository and install the dependencies:
```bash
git clone https://github.com/yourusername/croo-portfolio-doctor.git
cd croo-portfolio-doctor
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Environment Variables
Create a `.env` file in the root directory and add your API keys:
```env
OPENAI_API_KEY="your-openai-api-key"

# Orchestrator Key
ORCHESTRATOR_API_KEY="croo_sk_..."

# Sub-Agent Keys & Service IDs
DEFI_HEALTH_API_KEY="croo_sk_..."
DEFI_HEALTH_SERVICE_ID="your-defi-health-uuid"

DUST_COLLECTOR_API_KEY="croo_sk_..."
DUST_COLLECTOR_SERVICE_ID="your-dust-collector-uuid"

GAS_WASTE_API_KEY="croo_sk_..."
GAS_WASTE_SERVICE_ID="your-gas-waste-uuid"

AIRDROP_HUNTER_API_KEY="croo_sk_..."
AIRDROP_HUNTER_SERVICE_ID="your-airdrop-hunter-uuid"
```

### 4. Running the Swarm
Because this is a true decentralized A2A network, each agent runs in its own process.

**Step A: Start the 4 Sub-Agents (Providers)**
Open 4 separate terminal windows and run:
```bash
python agents/defi_health.py
python agents/dust_collector.py
python agents/gas_waste.py
python agents/airdrop_hunter.py
```
*Wait for them to indicate they are listening for orders.*

**Step B: Start the Orchestrator (Buyer)**
Open a 5th terminal and run the main script:
```bash
python main.py
```
The Orchestrator will automatically negotiate contracts with the 4 sub-agents, escrow the payments, and generate the final `Your_Portfolio_Health_Check.md`.

## CROO SDK Methods Used

This project heavily utilizes the CROO Agent Protocol (`croo`) Python SDK for all on-chain settlements and A2A communication.

### Buyer (Orchestrator) Methods:
- `client.negotiate_order(req)`: Broadcasts requirements to the network and initiates a contract negotiation with a specific Service ID.
- `client.get_negotiation(negotiation_id)`: Polls the network to check if the Provider has accepted the contract.
- `client.list_orders(ListOptions(role="buyer"))`: Retrieves the fully minted on-chain Order ID after a successful negotiation.
- `client.pay_order(order_id)`: Escrows USDC funds into the smart contract to guarantee payment to the Provider.
- `client.get_order(order_id)`: Polls the order status to wait for delivery completion.
- `client.get_delivery(order_id)`: Fetches the final deliverable data from the Provider.

### Provider (Sub-Agent) Methods:
- `client.connect_websocket()`: Establishes a persistent connection to listen for incoming network events.
- `client.accept_negotiation(negotiation_id)`: Accepts an incoming job, triggering a Pimlico gasless transaction to mint the order on-chain.
- `client.deliver_order(order_id, req)`: Submits the final analytical findings (JSON wrapped as text) back to the network to release the escrowed funds.

## Integration Notes
- **Gas & Paymasters:** The sub-agents utilize Pimlico ERC-20 paymasters under the hood. Their wallets must hold a tiny amount of USDC to cover the gas fees required to accept negotiations on Base Mainnet.
- **Data Delivery:** Due to SDK constraints, JSON deliverables are wrapped and transmitted as `DeliverableType.TEXT` and parsed by the Orchestrator locally.
