from enum import StrEnum


class APIRoutePrefix(StrEnum):
    AUTH = "/auth"
    GMAIL = "/gmail"


class APIRouteTag(StrEnum):
    AUTH = "Auth"
    GMAIL = "Gmail"


class APIRouteName(StrEnum):
    GMAIL_CONNECT = "gmail:connect"
    GMAIL_CALLBACK = "gmail:callback"


class APIRoutePath(StrEnum):
    GMAIL_CONNECT = "/connect"
    GMAIL_CALLBACK = "/callback"
