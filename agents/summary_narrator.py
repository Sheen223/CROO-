import os
import json
from openai import OpenAI
from dotenv import load_dotenv

load_dotenv()

def generate_report(aggregated_data):
    """
    Takes all raw JSON outputs and uses an LLM to generate a prioritized, 
    human-readable markdown report.
    """
    client = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
    
    prompt = f"""
    You are the Summary Narrator Agent for 'The On-Chain Portfolio Doctor'.
    Your job is to read the raw data provided by specialized sub-agents and 
    produce a clean, human-readable markdown report titled "Your Portfolio Health Check".
    
    Rank all recommendations by urgency and potential dollar impact. Tell the user 
    exactly what to do next to save or make money.
    
    Raw Data:
    {json.dumps(aggregated_data, indent=2)}
    
    Output strictly as a Markdown document.
    """
    
    # If the user hasn't provided a real API key, return a mock response
    if not os.getenv("OPENAI_API_KEY") or os.getenv("OPENAI_API_KEY") == "your-openai-api-key-here":
        return "# Your Portfolio Health Check\n\n*Note: OpenAI API Key not configured. Showing mock report.*\n\n## 🚨 High Priority\n- **DeFi Liquidation Risk**: Aave V3 position is at risk (Health Factor 1.05).\n- **Rug Pull Risk**: PEPE token contract flagged as honeypot.\n\n## 💡 Optimizations\n- **Gas Waste**: 2 failed TXs costing ~0.0135 ETH.\n- **Dust Collection**: Consolidate DUST_TOKEN_1 and DUST_TOKEN_2."
        
    try:
        response = client.chat.completions.create(
            model="gpt-3.5-turbo", # Using 3.5 turbo for speed and cost, can be changed to gpt-4
            messages=[
                {"role": "system", "content": "You are a helpful DeFi portfolio analyst."},
                {"role": "user", "content": prompt}
            ]
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"# Error generating report\n{str(e)}"
