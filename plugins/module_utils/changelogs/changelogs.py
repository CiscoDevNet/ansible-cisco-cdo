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


class Changelogs:
    """Base class for CDO user operations"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    def get_logs(self):
        """Return change log detail using a combination of search_text and query return change logs"""
        path = f"{CDOAPI.CHANGELOGS.value}?limit={self.module_params.get('limit')}&offset={self.module_params.get('offset')}"
        # if searchText...
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def list_logs(self):
        """Get a list of Change Logs in the CDO tenant using a combination of search_text and query"""
        pass
