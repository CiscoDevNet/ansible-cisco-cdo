# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.query import CDOQuery
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.errors import DeviceNotFound, ObjectNotFound, TooManyMatches
import urllib.parse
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

    def delete_device(self):
        """Delete a device by device uid or name"""
        results = CDORequests.delete(
            self.http_session,
            f"https://{self.endpoint}",
            path=f"{CDOAPI.DEVICES.value}/{self.module_params.get('device_uid')}",
        )
        return f"{results} - device deleted"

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

    def get_lar_list(self):
        """Return a list of lars (SDC/CDG from CDO)"""
        path = CDOAPI.LARS.value
        query = CDOQuery.get_lar_query(self.module_params)
        if query is not None:
            path = f"{path}?q={urllib.parse.quote_plus(query)}"
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def inventory_count(self, filter: str = None):
        """Given a filter criteria, return the number of devices that match the criteria"""
        return CDORequests.get(
            self.http_session, f"https://{self.endpoint}", path=f"{CDOAPI.DEVICES.value}?agg=count&q={filter}"
        )["aggregationQueryResult"]

    def get_specific_device(self, uid: str) -> str:
        """Given a device uid, retrieve the device specific details"""
        path = CDOAPI.SPECIFIC_DEVICE.value.replace("{uid}", uid)
        return CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)

    def get_cdfmc(self):
        """Get the cdFMC object for this tenant if one exists"""
        query = CDOQuery.get_cdfmc_query()
        response = CDORequests.get(
            self.http_session, f"https://{self.endpoint}", path=f"{CDOAPI.DEVICES.value}?q={query['q']}"
        )
        if len(response) == 0:
            raise DeviceNotFound("A cdFMC was not found in this tenant")
        return response[0]

    def working_set(self, uid: str):
        """Return a working set object"""
        data = {
            "selectedModelObjects": [{"modelClassKey": "targets/devices", "uuids": [uid]}],
            "workingSetFilterAttributes": [],
        }
        return CDORequests.post(
            self.http_session, f"https://{self.endpoint}", path=f"{CDOAPI.WORKSET.value}", data=data
        )

    def get_cdfmc_access_policy_list(
        self,
        cdfmc_host: str,
        domain_uid: str,
        limit: int = 50,
        offset: int = 0,
        access_list_name=None,
    ):
        """Given the domain uuid of the cdFMC, retrieve the list of access policies"""
        # TODO: use the FMC collection to retrieve this
        self.http_session.headers["fmc-hostname"] = cdfmc_host
        path = f"{CDOAPI.FMC_ACCESS_POLICY.value.replace('{domain_uid}', domain_uid)}"
        path = f"{path}?{CDOQuery.get_cdfmc_policy_query(limit, offset, access_list_name)}"
        response = CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)
        if response["paging"]["count"] == 0:
            if access_list_name is not None:
                raise ObjectNotFound(f"Access Policy {access_list_name} not found on cdFMC.")
        return response
