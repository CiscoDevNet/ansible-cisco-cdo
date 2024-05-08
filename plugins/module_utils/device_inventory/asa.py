# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

import requests
from time import sleep
from ansible_collections.cisco.cdo.plugins.module_utils.crypto import CDOCrypto
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.device_inventory.inventory import Inventory
from ansible_collections.cisco.cdo.plugins.module_utils.errors import (
    SDCNotFound,
    InvalidCertificate,
    DeviceUnreachable,
    DuplicateObject,
    APIError,
    CredentialsFailure,
    OnboardingFailed,
)

# fmt: off
# Remove for publishing....
import logging
logging.basicConfig()
logger = logging.getLogger('asa')
fh = logging.FileHandler('/tmp/asa.log')
fh.setLevel(logging.DEBUG)
logger.setLevel(logging.DEBUG)
logger.addHandler(fh)
logger.debug("ASA Logger started......")
# fmt: on


class ASA_Inventory(Inventory):
    """Class used for CDO ASA Operations (Extends the Inventory base class in inventory.py)"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    def poll_add_asa(self, polling_url, polling_timer=2):
        while True:
            result = CDORequests.get(self.http_session, polling_url)
            logger.debug(f"polling_result: {result}")
            if result.get("cdoTransactionStatus") == "DONE":
                return result
            elif result.get("cdoTransactionStatus") == "ERROR":
                if "ERR_COMMUNICATION" in result.get("errorDetails", {}).get("detailedErrorMessage", ""):
                    raise DeviceUnreachable(result.get("errorDetails").get("detailedErrorMessage"))
                else:
                    raise OnboardingFailed(result.get("errorMessage", "Unknown Error"))
            sleep(polling_timer)

    def add_asa(self):
        """Add ASA device to CDO"""
        # TODO: Support labels
        asa = {
            "name": self.module_params.get("name"),
            "deviceAddress": self.module_params.get("device_address"),
            "connectorType": self.module_params.get("connector_type").upper(),
            "ignoreCertificate": False,
            "username": self.module_params.get("username"),
            "password": self.module_params.get("password"),
            "labels": {},
        }

        if self.module_params.get("ignore_certificate"):
            asa["ignoreCertificate"] = True
        if self.module_params.get("connector_type").upper() == "SDC":
            asa["connectorName"] = self.module_params.get("connector_name")

        try:
            path = CDOAPI.ASAS.value
            transaction = CDORequests.post(self.http_session, f"https://{self.endpoint}", path=path, data=asa)
            return self.poll_add_asa(transaction.get("transactionPollingUrl"))
            # TODO get device details to return
        except DuplicateObject as e:
            # TODO: Delete device if this step fails...
            raise e
        except DeviceUnreachable as e:
            raise e
        except OnboardingFailed as e:
            logger.debug("Raising nested...")
            raise e
