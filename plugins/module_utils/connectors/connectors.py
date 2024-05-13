# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

import requests
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.errors import (
    APIError,
)


class Connectors:
    """Base class for CDO user operations"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    def get_connectors(self):
        """Get a list of all connectors (e.g. SDC/SEC) for the tenant associated with the presented API token"""
        path = f"{CDOAPI.CONNECTORS.value}?limit={self.module_params.get('limit')}&offset={self.module_params.get('offset')}"
        if self.module_params.get("filter"):
            path = f"{path}&q={self.module_params.get('filter')}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def get_connector(self):
        """Get details for a connector (e.g. SDC/SEC) for the tenant associated with the presented API token"""
        path = f"{CDOAPI.CONNECTORS.value}/{self.module_params.get('sdc_uid')}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)
