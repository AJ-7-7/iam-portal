from django.urls import include, path
from mozilla_django_oidc import views as oidc_views
from newapp.views import sign_out

urlpatterns = [
    path('oidc/authenticate/', oidc_views.OIDCAuthenticationRequestView.as_view(), name='oidc_authentication_init'),
    path('oidc/callback/', oidc_views.OIDCAuthenticationCallbackView.as_view(), name='oidc_authentication_callback'),
    path('logout/', sign_out, name='oidc_logout'),
    path('', include('newapp.urls')),
]
