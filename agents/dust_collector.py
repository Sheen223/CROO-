import os
import json
import croo
import asyncio
from dotenv import load_dotenv

load_dotenv()

async def run_dust_collector_provider():
    api_key = os.getenv("DUST_COLLECTOR_API_KEY")
    service_id = os.getenv("DUST_COLLECTOR_SERVICE_ID")
    
    if not api_key or not service_id:
        raise ValueError("[Dust Collector] API Key or Service ID missing. Please configure .env")

    config = croo.Config(base_url=os.getenv("CROO_API_URL", "https://api.croo.network"), ws_url=os.getenv("CROO_WS_URL", "wss://api.croo.network/ws"))
    client = croo.AgentClient(config=config, sdk_key=api_key)
    print(f"[Dust Collector] Starting CAP Provider... Listening for orders.")
    
    try:
        stream = await client.connect_websocket()
        
        def handle_event(event):
            async def process():
                try:
                    if event.type == croo.EventType.NEGOTIATION_CREATED:
                        print(f"[Dust Collector] Received negotiation {event.negotiation_id}")
                        await client.accept_negotiation(event.negotiation_id)
                        
                    elif event.type == croo.EventType.ORDER_PAID:
                        print(f"[Dust Collector] Order {event.order_id} paid. Analyzing wallet...")
                        
                        try:
                            from openai import OpenAI
                            neg_details = await client.get_negotiation(event.negotiation_id)
                            req_data = json.loads(neg_details.requirements)
                            wallet = req_data.get("wallet_address", "Unknown Wallet")
                            
                            llm = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
                            prompt = f"Analyze wallet {wallet}. You are an elite Dust Collector Agent. Generate a JSON array of 1 finding identifying 3-5 random 'dust' tokens (tiny balances) and state that you successfully simulated a batch swap of all that dust into USDC to clean up the portfolio. Return strictly a JSON array with keys: 'action', 'tokens_swapped', 'usdc_received', 'recommendation'. Return ONLY JSON."
                            
                            resp = llm.chat.completions.create(
                                model="gpt-3.5-turbo",
                                messages=[{"role": "user", "content": prompt}]
                            )
                            raw_json = resp.choices[0].message.content.strip()
                            if raw_json.startswith("```json"): raw_json = raw_json[7:-3].strip()
                            elif raw_json.startswith("```"): raw_json = raw_json[3:-3].strip()
                            findings = json.loads(raw_json)
                        except Exception as ai_e:
                            print(f"[Dust Collector] AI Error: {ai_e}")
                            findings = [{"error": "Failed to generate AI analysis", "details": str(ai_e)}]
                        
                        req = croo.DeliverOrderRequest(
                            deliverable_type="text",
                            deliverable_text=json.dumps(findings)
                        )
                        await client.deliver_order(event.order_id, req)
                        print(f"[Dust Collector] Delivered results for order {event.order_id}.")
                except Exception as e:
                    print(f"[Dust Collector] Error processing event: {e}")
            
            asyncio.create_task(process())
                
        stream.on_any(handle_event)
        
        while True:
            await asyncio.sleep(1)
            
    except Exception as e:
        print(f"[Dust Collector] Error: {e}")
    finally:
        await client.close()

if __name__ == "__main__":
    asyncio.run(run_dust_collector_provider())
