# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

# fmt: off
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.device_inventory.inventory import Inventory
import requests
# fmt: on

# fmt: off
# Remove for publishing....
import logging
logging.basicConfig()
logger = logging.getLogger('delete')
fh = logging.FileHandler('/tmp/delete.log')
fh.setLevel(logging.DEBUG)
logger.setLevel(logging.DEBUG)
logger.addHandler(fh)
logger.debug("delete Logger started......")
# fmt: on


class DeleteInventory(Inventory):
    """Class used to remove ASA/IOS/FTD devices from CDO/cdFMC (Extends the Inventory base class in inventory.py)"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint

    def delete_device(self):
        """Delete a device by device uid"""
        result = CDORequests.delete(
            self.http_session,
            f"https://{self.endpoint}",
            path=f"{CDOAPI.DEVICES.value}/{self.module_params.get('device_uid')}",
        )
        return result
