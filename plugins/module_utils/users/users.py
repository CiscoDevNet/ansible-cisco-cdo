# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

import requests
from time import sleep
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.errors import (
    APIError,
)


class Users:
    """Base class for CDO user operations"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    def get_users(self):
        """Get a list of all users and attributes for the tenant associated with the presented API token"""
        path = f"{CDOAPI.USERS.value}?limit={self.module_params.get('limit')}&offset={self.module_params.get('offset')}"
        if self.module_params.get("filter"):
            path = f"{path}&q={self.module_params.get('filter')}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def get_user(self):
        """Get details for a user for the tenant associated with the presented API token"""
        path = f"{CDOAPI.USERS.value}/{self.module_params.get('user_uid')}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def create_user(self):
        """Add a user for the tenant associated with the presented API token"""
        data = {
            "name": self.module_params.get("name"),
            "role": self.module_params.get("role"),
            "apiOnlyUser": self.module_params.get("api_only_user"),
        }
        return CDORequests.post(self.http_session, f"https://{self.endpoint}", path=CDOAPI.USERS.value, data=data)

    def delete_user(self):
        """Delete a user by user id in the tenant associated with the presented API token"""
        path = f"{CDOAPI.USERS.value}/{self.module_params.get('user_uid')}"
        return CDORequests.delete(self.http_session, f"https://{self.endpoint}", path=path)

    def generate_api_token(self):
        """Generate an API token for the given user id"""
        path = f"{CDOAPI.USERS.value}/{self.module_params.get('api_user_id')}/apiToken/generate"
        return CDORequests.post(self.http_session, f"https://{self.endpoint}", path=path)

    def revoke_api_token(self):
        """Revoke an API token for the given user id"""
        path = f"{CDOAPI.USERS.value}/{self.module_params.get('api_user_id')}/apiToken/revoke"
        return CDORequests.post(self.http_session, f"https://{self.endpoint}", path=path)

    def token_info(self):
        """For the token presented, return details about the token (role, username, etc)"""
        path = f"{CDOAPI.TOKEN.value}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)
