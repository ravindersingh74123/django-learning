from .msal_client import MSALClient
from .graph_client import GraphClient
from typing import Dict, Any

class MicrosoftOAuth:
    @staticmethod
    def get_login_url(state: str) -> str:
        client = MSALClient()
        return client.get_authorization_url(state)

    @staticmethod
    def authenticate(code: str) -> Dict[str, Any]:
        """
        Exchanges code for token, fetches user info from Graph, and returns normalized user data.
        """
        msal_client = MSALClient()
        tokens = msal_client.exchange_code_for_tokens(code)
        
        access_token = tokens.get("access_token")
        if not access_token:
            raise ValueError("No access token returned from Microsoft")

        graph_client = GraphClient(access_token)
        user_info = graph_client.get_user_profile()

        return MicrosoftOAuth._normalize_user_info(user_info)

    @staticmethod
    def _normalize_user_info(user_info: dict) -> Dict[str, Any]:
        """
        Converts MS Graph specific fields to generic application fields.
        """
        email = user_info.get("mail") or user_info.get("userPrincipalName")
        if not email:
            raise ValueError("Email not provided by Microsoft identity provider")

        full_name = " ".join(
            filter(None, [user_info.get("givenName"), user_info.get("surname")])
        )

        return {
            "email": email.lower(),
            "full_name": full_name or email,
            "provider_id": user_info.get("id")
        }
