import requests
from typing import Dict, Any

class GraphClient:
    def __init__(self, access_token: str):
        self.access_token = access_token
        self.base_url = "https://graph.microsoft.com/v1.0"

    def get_user_profile(self) -> Dict[str, Any]:
        """
        Fetch the current authenticated user's profile from Microsoft Graph.
        """
        headers = {
            "Authorization": f"Bearer {self.access_token}",
            "Accept": "application/json"
        }
        response = requests.get(
            f"{self.base_url}/me",
            headers=headers,
            timeout=10
        )
        
        if not response.ok:
            raise Exception(f"Graph API request failed: {response.status_code} {response.text}")
            
        return response.json()
