
import httpx
import logging
from typing import Optional
import ipaddress

logger = logging.getLogger(__name__)

async def get_location_from_ip(ip: str) -> Optional[str]:
    """
    通过 IP 获取地理位置 (城市/省份)
    使用 ip-api.com (免费版)
    """
    if not ip or ip in ("127.0.0.1", "localhost", "::1"):
        logger.debug(f"Skipping location lookup for local/empty IP: {ip}")
        return None
        
    # Check if private IP
    try:
        ip_obj = ipaddress.ip_address(ip)
        if ip_obj.is_private:
            logger.debug(f"Skipping location lookup for private IP: {ip}")
            return None
    except ValueError:
        logger.warning(f"Invalid IP address: {ip}")
        return None

    url = f"http://ip-api.com/json/{ip}?lang=zh-CN"
    
    try:
        async with httpx.AsyncClient(timeout=3.0) as client:
            response = await client.get(url)
            if response.status_code == 200:
                data = response.json()
                if data.get("status") == "success":
                    # 优先返回城市，其次省份
                    city = data.get("city")
                    region = data.get("regionName")
                    
                    location = city if city else region
                    if location:
                        # 移除可能的 "市" 或 "省" 后缀以匹配模糊搜索??
                        # 其实我们的推荐算法是用 LIKE '%location%'，所以保留后缀也可以，
                        # 但为了更通用的匹配，用户输入通常不带后缀，而 API 返回可能带。
                        # 这里简单处理一下: 如果包含，可以保留，反正推荐算法里是 LIKE
                        logger.info(f"Resolved IP {ip} to location: {location}")
                        return location
                else:
                    logger.warning(f"IP-API lookup failed for {ip}: {data.get('message')}")
            else:
                logger.warning(f"IP-API returned status {response.status_code}")
    except Exception as e:
        logger.error(f"Error resolving IP location: {e}")
        
    return None
