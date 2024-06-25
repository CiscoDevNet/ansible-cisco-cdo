# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

import requests
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.polling import Polling
from ansible_collections.cisco.cdo.plugins.module_utils.errors import (
    APIError,
)


class CLI:
    """Base class for CDO user operations"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    def get_macros(self):
        """Return a list of cli macros available to execute"""
        path = (
            f"{CDOAPI.MACROS.value}?limit={self.module_params.get('limit')}&offset={self.module_params.get('offset')}"
        )
        if self.module_params.get("filter"):
            path = f"{path}&q={self.module_params.get('filter')}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def get_macro(self):
        """Return a cli macro"""
        path = f"{CDOAPI.MACROS.value}/{self.module_params.get('uid')}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def exec_macro(self, polling_timer=2, poller_timeout=30):
        """Execute a cli macro"""
        path = f"{CDOAPI.CLI_EXEC.value}/executeMacro"
        data = {
            "macroUid": self.module_params.get("uid"),
            "parameters": self.module_params.get("parameters"),
            "deviceUids": self.module_params.get("device_uids"),
        }
        polling_info = CDORequests.post(self.http_session, f"https://{self.endpoint}", path=path, data=data)
        poller_result = Polling.poll_result(
            self.http_session,
            polling_info.get("transactionPollingUrl"),
            polling_timer=polling_timer,
            timeout=poller_timeout,
        )
        return self.cli_results(poller_result.get("entityUid"))

    def cli_results(self, entity_uid: str):
        path = f"{CDOAPI.CLI_RESULTS.value}/{entity_uid}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)
