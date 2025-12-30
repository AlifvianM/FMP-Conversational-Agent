import aiohttp
import asyncio
from agent1.config import settings

FMP_BASE = settings.FMP_BASE
API_KEY = settings.FMP_API_KEY


async def fetch_json(session, url):
    async with session.get(url) as resp:
        resp.raise_for_status()
        return await resp.json()

async def analyze_stock_competitors(ticker: str):
    """
    Compound Tool:
    - Get Real-time Price
    - Get Peers List
    - Fetch 3 peers' profiles
    - Return combined analysis
    """

    async with aiohttp.ClientSession(connector=aiohttp.TCPConnector(limit=3)) as session:

        price_url = f"{FMP_BASE}/quote?symbol={ticker}&apikey={API_KEY}"
        peers_url = f"{FMP_BASE}/stock-peers?symbol={ticker}&apikey={API_KEY}"

        price_task = asyncio.create_task(fetch_json(session, price_url))
        peers_task = asyncio.create_task(fetch_json(session, peers_url))

        price_data, peers_data = await asyncio.gather(price_task, peers_task)

        if not price_data:
            return {"error": f"Cannot fetch price for {ticker}"}

        price_info = price_data[0]

        peers_list = sorted(peers_data, key=lambda x: x["mktCap"], reverse=True)
        top_peers = [item["symbol"] for item in peers_list[:3]]  # top 3 peers only

        peer_profile_tasks = []
        for p in top_peers:
            url = f"{FMP_BASE}/profile?symbol={p}&apikey={API_KEY}"
            peer_profile_tasks.append(fetch_json(session, url))

        peer_profiles_raw = await asyncio.gather(*peer_profile_tasks)

        peer_profiles = {
            peer: (data[0] if data else None)
            for peer, data in zip(top_peers, peer_profiles_raw)
        }

        return {
            "ticker": ticker,
            "current_price": price_info,
            "top_3_peers": top_peers,
            "peer_profiles": peer_profiles,
        }



async def get_market_status(ticker: str):
    """
    Independent Tool:
    Wraps FMP endpoint to get market status.
    """

    profile_url = f"{FMP_BASE}/profile?symbol={ticker}&apikey={API_KEY}"

    async with aiohttp.ClientSession() as session:
        data = await fetch_json(session, profile_url)

        if data:
            exchange = data[0].get("exchange")
            exchange_url = f"{FMP_BASE}/exchange-market-hours?exchange={exchange}&apikey={API_KEY}"
            
            exchange_data = await fetch_json(session, exchange_url)
            if exchange_data:
                is_market_open = exchange_data[0].get("isMarketOpen")
                opening_hour = exchange_data[0].get("openingHour")
                closing_hour = exchange_data[0].get("closingHour")
                timezone = exchange_data[0].get("timezone")

                if is_market_open:
                    return {"exchange": exchange, "is_open": True, "opening_hour": opening_hour, "closing_hour": closing_hour, "timezone": timezone}
                else:
                    return {"exchange": exchange, "is_open": False, "opening_hour": opening_hour, "closing_hour": closing_hour, "timezone": timezone}
            else:
                return {"message": f"fetch exchange data failed for {exchange}"}
        else:
            return {"message": f"fetch profile data failed for {ticker}"}
                