import aiohttp
import ssl
import logging
from typing import Optional, Dict

logger = logging.getLogger(__name__)

class OutlineVPN:
    def __init__(self, api_url: str, cert_sha256: str = None):
        self.api_url = api_url.rstrip('/')
        self.cert_sha256 = cert_sha256

    async def create_access_key(self, user_id: int) -> Optional[Dict]:
        """
        Create new access key in Outline Manager
        Returns: {"id": "1", "accessUrl": "ss://..."}
        """
        try:
            # Configure SSL context to skip verification if needed
            ssl_context = ssl.create_default_context()
            if self.cert_sha256:
                # In production, implement proper cert pinning
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE

            async with aiohttp.ClientSession() as session:
                async with session.post(
                    f"{self.api_url}/access-keys",
                    ssl=ssl_context if self.cert_sha256 else None
                ) as response:
                    if response.status == 201:
                        data = await response.json()
                        key_id = data.get("id")

                        # Set name for the key
                        if key_id:
                            await self.set_key_name(key_id, f"User_{user_id}", ssl_context)

                        logger.info(f"Created Outline key {key_id} for user {user_id}")
                        return data
                    else:
                        logger.error(f"Failed to create Outline key: {response.status}")
                        return None
        except Exception as e:
            logger.error(f"Error creating Outline key: {e}")
            return None

    async def set_key_name(self, key_id: str, name: str, ssl_context=None):
        """Set name for access key"""
        try:
            async with aiohttp.ClientSession() as session:
                async with session.put(
                    f"{self.api_url}/access-keys/{key_id}/name",
                    json={"name": name},
                    ssl=ssl_context
                ) as response:
                    if response.status == 204:
                        logger.info(f"Set name for key {key_id}: {name}")
                    return response.status == 204
        except Exception as e:
            logger.error(f"Error setting key name: {e}")
            return False

    async def delete_access_key(self, key_id: str) -> bool:
        """Delete access key"""
        try:
            ssl_context = ssl.create_default_context()
            if self.cert_sha256:
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE

            async with aiohttp.ClientSession() as session:
                async with session.delete(
                    f"{self.api_url}/access-keys/{key_id}",
                    ssl=ssl_context if self.cert_sha256 else None
                ) as response:
                    success = response.status == 204
                    if success:
                        logger.info(f"Deleted Outline key {key_id}")
                    return success
        except Exception as e:
            logger.error(f"Error deleting Outline key: {e}")
            return False

    async def get_server_info(self) -> Optional[Dict]:
        """Get server information"""
        try:
            ssl_context = ssl.create_default_context()
            if self.cert_sha256:
                ssl_context.check_hostname = False
                ssl_context.verify_mode = ssl.CERT_NONE

            async with aiohttp.ClientSession() as session:
                async with session.get(
                    f"{self.api_url}/../server",
                    ssl=ssl_context if self.cert_sha256 else None
                ) as response:
                    if response.status == 200:
                        return await response.json()
                    return None
        except Exception as e:
            logger.error(f"Error getting server info: {e}")
            return None
