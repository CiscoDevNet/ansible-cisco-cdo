# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

from time import sleep
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.errors import PollingError, PollingTimeOutError


class Polling:
    """Class used for polling"""

    @staticmethod
    def poll_result(http_session, polling_url, polling_timer=2, timeout=30):
        """Poll the async API results until done, error returned, or timeout"""
        while timeout > 0:
            result = CDORequests.get(http_session, polling_url)
            if result.get("cdoTransactionStatus") == "DONE":
                return result
            elif result.get("cdoTransactionStatus") == "ERROR":
                raise PollingError(result.get("errorMessage", "Async polling of API call returned an error"))
            sleep(polling_timer)
            timeout -= 1
        raise PollingTimeOutError(result.get("errorMessage", "Async polling of API returned an error"))
