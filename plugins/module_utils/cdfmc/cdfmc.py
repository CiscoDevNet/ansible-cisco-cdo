# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

import requests
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests


class CdFMC:
    """Base class for CdFMC API requests"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    def cdfmc_get(self):
        """Given a cdFMC API endpoint, make the GET request to the cdFMC and return the response"""
        path = f"{CDOAPI.CDFMC_PROXY.value}{self.module_params.get('fmc_api')}"
        query = self.module_params.get("query")
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path, query=query)

    def cdfmc_post(self):
        """Given a cdFMC API endpoint, make the GET request to the cdFMC and return the response"""
        path = f"{CDOAPI.CDFMC_PROXY.value}{self.module_params.get('fmc_api')}"
        query = self.module_params.get("query")
        if self.module_params.get("data_bulk"):
            data = self.module_params.get("data_bulk")
        else:
            data = self.module_params.get("data")
        return CDORequests.post(self.http_session, f"https://{self.endpoint}", path=path, query=query, data=data)

    def cdfmc_put(self):
        """Given a cdFMC API endpoint, make the GET request to the cdFMC and return the response"""
        path = f"{CDOAPI.CDFMC_PROXY.value}{self.module_params.get('fmc_api')}"
        query = self.module_params.get("query")
        data = self.module_params.get("data")
        return CDORequests.put(self.http_session, f"https://{self.endpoint}", path=path, query=query, data=data)

    def cdfmc_delete(self):
        """Given a cdFMC API endpoint, make the GET request to the cdFMC and return the response"""
        path = f"{CDOAPI.CDFMC_PROXY.value}{self.module_params.get('fmc_api')}"
        return CDORequests.delete(self.http_session, f"https://{self.endpoint}", path=path)

    # TODO: PATCH
