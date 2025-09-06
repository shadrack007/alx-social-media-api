from channels.db import database_sync_to_async
from channels.middleware import BaseMiddleware
from django.conf import settings
from django.contrib.auth import get_user_model
from django.contrib.auth.models import AnonymousUser
from jwt import decode as jwt_decode, InvalidTokenError

User = get_user_model()


@database_sync_to_async
def get_user(user_id):
    print("user id", user_id)
    try:
        return User.objects.get(id = user_id)
    except User.DoesNotExist:
        return AnonymousUser()


class JWTAuthMiddleware(BaseMiddleware):

    async def __call__(self, scope, receive, send):
        # Default to anonymous user
        scope["user"] = AnonymousUser()

        headers = dict(scope["headers"])
        auth_header = headers.get(b"authorization", None)

        if auth_header:
            try:
                token_name, token = auth_header.decode().split()
                if token_name.lower() == "bearer":
                    print('bearer token', settings.SECRET_KEY)
                    decoded_data = jwt_decode(token, settings.SECRET_KEY, algorithms = "HS256")
                    print('decoded data', decoded_data)
                    user = await get_user(decoded_data["user_id"])

                    scope["user"] = user
            except (InvalidTokenError, ValueError, KeyError) as e:
                # If token invalid, keep AnonymousUser
                print("Error decoding", e)
                pass

        return await super().__call__(scope, receive, send)
