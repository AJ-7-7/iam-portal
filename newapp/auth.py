"""Bind local identity to the verified issuer and subject, never email."""
import hashlib
from django.conf import settings
from django.core.exceptions import SuspiciousOperation
from mozilla_django_oidc.auth import OIDCAuthenticationBackend

class SubjectBackend(OIDCAuthenticationBackend):
    def verify_token(self, token, **kwargs):
        claims = super().verify_token(token, **kwargs)
        if not claims or claims.get('iss') != settings.OIDC_ISSUER:
            raise SuspiciousOperation('Invalid token issuer')
        audience = claims.get('aud', [])
        audience = [audience] if isinstance(audience, str) else audience
        if settings.OIDC_RP_CLIENT_ID not in audience or not claims.get('sub'):
            raise SuspiciousOperation('Invalid token audience or subject')
        if (len(audience) > 1 or 'azp' in claims) and claims.get('azp') != settings.OIDC_RP_CLIENT_ID:
            raise SuspiciousOperation('Invalid authorized party')
        import time
        if not isinstance(claims.get('exp'), (int, float)) or claims['exp'] <= time.time():
            raise SuspiciousOperation('Expired token')
        return claims

    def get_userinfo(self, access_token, id_token, payload):
        claims = super().get_userinfo(access_token, id_token, payload)
        if claims.get('sub') != payload.get('sub'):
            raise SuspiciousOperation('UserInfo subject mismatch')
        return claims

    def verify_claims(self, claims):
        return isinstance(claims.get('sub'), str) and bool(claims['sub'])

    def get_username(self, claims):
        return 'oidc_' + hashlib.sha256((settings.OIDC_ISSUER + '\0' + claims['sub']).encode()).hexdigest()

    def filter_users_by_claims(self, claims):
        return self.UserModel.objects.filter(username=self.get_username(claims))

    def create_user(self, claims):
        return self.UserModel.objects.create_user(username=self.get_username(claims), email=claims.get('email', ''))
