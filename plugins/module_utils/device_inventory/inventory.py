# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from time import sleep
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.errors import DeviceNotFound
import requests
import uuid


# fmt: off
# Remove for publishing....
import logging
logging.basicConfig()
logger = logging.getLogger('inventory')
fh = logging.FileHandler('/tmp/inventory.log')
fh.setLevel(logging.DEBUG)
logger.setLevel(logging.DEBUG)
logger.addHandler(fh)
logger.debug("Logger started......")
# fmt: on


class Inventory:
    """Base class for CDO inventory operations"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        logger.debug(f"module parameters: {self.module_params}")
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    # BEGIN Public API refactor

    # TODO: Move connectors to it's own module.....
    def get_connectors(self):
        path = f"{CDOAPI.CONNECTORS.value}?limit={self.module_params.get('limit')}&offset={self.module_params.get('offset')}"
        if self.module_params.get("filter"):
            path = f"{path}&q={self.module_params.get('filter')}"  # Lucene Query Syntax filtering. e.g. name:CDO_SDC-1
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def get_connector(self, uid):
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=f"{CDOAPI.CONNECTORS.value}/{uid}")

    def get_devices(self, filter=None):
        """Public API: Return a list of the full CDO device inventory"""
        path = (
            f"{CDOAPI.DEVICES.value}?limit={self.module_params.get('limit')}&offset={self.module_params.get('offset')}"
        )
        if filter:
            path = f"{path}&q={filter}"  # Lucene Query Syntax filtering. e.g. name:MY_ASA
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def get_device(self, uid: str):
        """Given a device uid, retrieve the specific device model of the device"""
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=f"{CDOAPI.DEVICES.value}/{uid}")

    def _poll_delete(self, transaction_url):
        """Wait for the async transaction to complete"""
        # TODO: Move to a generic helper collection
        # TODO: Set a timeout and raise timeout error
        while True:
            transaction = CDORequests.get(self.http_session, transaction_url)
            if transaction.get("cdoTransactionStatus") == "DONE":
                return transaction
            sleep(2)

    def delete_device(self):
        """Delete a device by device uid or name"""
        if self.module_params.get("device_type").upper() == "CDFMC_MANAGED_FTD":
            result = CDORequests.post(
                self.http_session,
                f"https://{self.endpoint}",
                path=f"{CDOAPI.FTDS.value}/cdfmcManaged/{self.module_params.get('device_uid')}/delete",
            )
            if not result:
                raise DeviceNotFound(f"Device with uid {self.module_params.get('device_uid')} not found")
            # return self._poll_delete(result.get("transactionPollingUrl"))
            return result
        else:
            result = CDORequests.delete(
                self.http_session,
                f"https://{self.endpoint}",
                path=f"{CDOAPI.DEVICES.value}/{self.module_params.get('device_uid')}",
            )
        return result

    ########################
    # END Public API refactor

    def is_device_in_sync(self, device_info: dict) -> bool:
        "Check to see if the device is out of sync or if there was an OOB Change"
        if device_info.get("configState") != "SYNCED" or device_info.get("oobDetectionState") == "OOB_CHANGE_DETECTED":
            return False
        return True

    def generate_uuid(self):
        """Generate a random UUID"""
        raw_uuid = uuid.uuid4().hex
        return f"{raw_uuid[0:8]}-{raw_uuid[8:12]}-{raw_uuid[12:16]}-{raw_uuid[16:20]}-{raw_uuid[20:]}"
