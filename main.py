import os
import json
import croo
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def run_orchestrator():
    print("[Orchestrator] Starting Phase 2: On-Chain Portfolio Doctor...")
    
    api_key = os.getenv("ORCHESTRATOR_API_KEY")
    if not api_key or api_key == "your-orchestrator-api-key":
        print("[Orchestrator] CRITICAL: Real ORCHESTRATOR_API_KEY missing.")
        return
        
    config = croo.Config(base_url=os.getenv("CROO_API_URL", "https://api.croo.network"), ws_url=os.getenv("CROO_WS_URL", "wss://api.croo.network/ws"))
    client = croo.AgentClient(config=config, sdk_key=api_key)
    
    service_ids = [
        os.getenv("DEFI_HEALTH_SERVICE_ID"),
        os.getenv("DUST_COLLECTOR_SERVICE_ID"),
        os.getenv("GAS_WASTE_SERVICE_ID"),
        os.getenv("AIRDROP_HUNTER_SERVICE_ID")
    ]
    
    wallet_address = "0x71C7656EC7ab88b098defB751B7401B5f6d8976F"
    print(f"[Orchestrator] Target Wallet: {wallet_address}")
    
    all_findings = []
    
    try:
        for service_id in service_ids:
            if not service_id:
                continue
                
            print(f"\n[Orchestrator] Negotiating with Sub-Agent: {service_id}...")
            
            req = croo.NegotiateOrderRequest(
                service_id=service_id,
                requirements=json.dumps({"wallet_address": wallet_address})
            )
            negotiation = await client.negotiate_order(req)
            print(f"[Orchestrator] Negotiation created: {negotiation.negotiation_id}")
            
            accepted = False
            for _ in range(10):
                neg_status = await client.get_negotiation(negotiation.negotiation_id)
                if neg_status.status == croo.NegotiationStatus.ACCEPTED:
                    accepted = True
                    break
                await asyncio.sleep(2)
                
            if not accepted:
                print(f"[Orchestrator] Negotiation timed out for {service_id}")
                continue
                
            order_id = None
            for _ in range(10):
                orders = await client.list_orders(croo.ListOptions(role="buyer"))
                for order in orders:
                    if order.negotiation_id == negotiation.negotiation_id:
                        order_id = order.order_id
                        break
                if order_id:
                    break
                await asyncio.sleep(2)
                    
            if not order_id:
                print(f"[Orchestrator] Could not find order for negotiation {negotiation.negotiation_id}")
                continue
                
            print(f"[Orchestrator] Order found: {order_id}. Waiting for on-chain confirmation...")
            
            order_ready = False
            for _ in range(15):
                order_check = await client.get_order(order_id)
                if order_check.status == croo.OrderStatus.CREATED:
                    order_ready = True
                    break
                await asyncio.sleep(2)
                
            if not order_ready:
                print(f"[Orchestrator] Order {order_id} failed to reach CREATED status.")
                continue
                
            print(f"[Orchestrator] Order {order_id} is fully created. Escrowing funds...")
            
            # Since the services cost 0.1 USDC, we MUST pay for the order!
            await client.pay_order(order_id)
            print(f"[Orchestrator] Order {order_id} paid (0.1 USDC). Awaiting delivery...")
            
            delivered = False
            delivery_data = None
            for _ in range(60):
                order_status = await client.get_order(order_id)
                if order_status.status == croo.OrderStatus.COMPLETED:
                    delivery = await client.get_delivery(order_id)
                    delivery_data = delivery.deliverable_text
                    delivered = True
                    break
                await asyncio.sleep(2)
                
            if delivered:
                print(f"[Orchestrator] Received delivery from {service_id}!")
                all_findings.append(json.loads(delivery_data))
            else:
                print(f"[Orchestrator] Delivery timed out for {service_id}")
                
        print("\n[Orchestrator] All sub-agents have completed their tasks. Processing final report...")
        
        import agents.summary_narrator as narrator
        final_report = narrator.generate_report(all_findings)
        
        with open("Your_Portfolio_Health_Check.md", "w", encoding="utf-8") as f:
            f.write(final_report)
            
        print("[Orchestrator] Finished! Report saved to Your_Portfolio_Health_Check.md")
        
    except Exception as e:
        print(f"[Orchestrator] Error during network interaction: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(run_orchestrator())
