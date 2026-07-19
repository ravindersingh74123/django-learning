import msal
from django.conf import settings

class MSALClient:
    def __init__(self):
        self.app = msal.ConfidentialClientApplication(
            settings.AZURE_CLIENT_ID,
            authority=f"https://login.microsoftonline.com/{settings.AZURE_TENANT_ID}",
            client_credential=settings.AZURE_CLIENT_SECRET,
        )
        self.scopes = (
            settings.AZURE_SCOPES.split()
            if isinstance(settings.AZURE_SCOPES, str)
            else settings.AZURE_SCOPES
        )
        self.redirect_uri = settings.AZURE_REDIRECT_URI

    def get_authorization_url(self, state: str) -> str:
        return self.app.get_authorization_request_url(
            self.scopes,
            state=state,
            redirect_uri=self.redirect_uri,
            prompt="select_account",
        )

    def exchange_code_for_tokens(self, code: str) -> dict:
        result = self.app.acquire_token_by_authorization_code(
            code,
            scopes=self.scopes,
            redirect_uri=self.redirect_uri,
        )
        if "error" in result:
            raise ValueError(f"Failed to acquire token: {result.get('error_description', result.get('error'))}")
        return result
