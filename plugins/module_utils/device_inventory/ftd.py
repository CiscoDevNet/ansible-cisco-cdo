# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

# fmt: off
import requests
import urllib.parse
from time import sleep
from ansible_collections.cisco.cdo.plugins.module_utils.api_endpoints import CDOAPI
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.device_inventory.inventory import Inventory
from ansible_collections.cisco.cdo.plugins.module_utils.errors import (
    DeviceNotFound,
    AddDeviceFailure,
    DuplicateObject,
    ObjectNotFound,
    CreateDeviceTimeout
)
# fmt: on


class FTDInventory(Inventory):
    """Class used for CDO FTD Operations (Extends the Inventory base class in inventory.py)"""

    def __init__(self, module_params: dict, http_session: requests.session, endpoint: str):
        self.module_params = module_params
        self.http_session = http_session
        self.endpoint = endpoint
        self.changed = False

    def get_cdfmc_domains(self):
        """Return cdFMC domains"""
        # TODO: Remove once CDO API returns the global domain
        return CDORequests.get(
            self.http_session,
            f"https://{self.endpoint}",
            path=f"{CDOAPI.CDFMC_PROXY.value}/api/fmc_platform/v1/info/domain",
        )

    def _get_fmc_global_domain(self, domains: dict):
        """Given a list of FMC domain, return the domainId of the global domain"""
        # TODO: Remove once CDO API returns the global domain
        for domain in domains.get("items"):
            if domain.get("name").lower() == "global":
                return domain.get("uuid")

    def get_cdfmc_access_policy_list(self, domain_id: str, name=""):
        """Return a list of access-policies on the cdFMC"""
        query = {}
        path = f"{CDOAPI.CDFMC_PROXY.value}/api/fmc_config/v1/domain/{domain_id}/policy/accesspolicies"
        # The CDO proxy api is not handling query params correct yet
        # when it does we can do a better search....
        # if name:
        #     path = f"{path}?name={urllib.parse.quote(name)}"
        result = CDORequests.get(self.http_session, f"https://{self.endpoint}", path=path)
        for acl in result.get("items"):
            if acl.get("name").lower() == name.lower():
                return acl

    def create_ftd(self, manager="CDFMC"):
        """Add an FTD to CDO via CLI or LTP process"""
        try:
            if manager == "CDFMC":
                cdfmc_domain = self._get_fmc_global_domain(self.get_cdfmc_domains())

                access_policy = self.get_cdfmc_access_policy_list(
                    cdfmc_domain, name=self.module_params.get("access_control_policy")
                )
            data = {
                "name": self.module_params.get("device_name"),
                "licenses": self.module_params.get("license"),
                "performanceTier": self.module_params.get("performance_tier"),
                "virtual": self.module_params.get("is_virtual"),
                "deviceType": self.module_params.get("device_type"),
                "fmcAccessPolicyUid": access_policy.get("id"),
            }
            transaction = self.poll_create_ftd(
                CDORequests.post(self.http_session, f"https://{self.endpoint}", path=CDOAPI.FTDS.value, data=data)
            )
            return transaction
        except DeviceNotFound as e:
            raise e
        except ObjectNotFound as e:
            raise e

    def register_ftd(self, ftd_uid):
        path = ""
        return CDORequests.post(
            self.http_session,
            f"https://{self.endpoint}",
            path=f"{CDOAPI.FTDS.value}/register",
            data={"ftdUid": ftd_uid},
        )

    def poll_create_ftd(self, transaction: dict):
        timer = 0
        while True:
            status = CDORequests.get(self.http_session, transaction.get("transactionPollingUrl"))
            if status["cdoTransactionStatus"] == "DONE":
                return status
            timer += 1
            sleep(1)
            if timer > 20:
                raise CreateDeviceTimeout("Timeout waiting for CDO to create FTD device")

    # def add_ftd_ltp(self, ftd_device: dict, fmc_uid: str):
    #    """Onboard an FTD to cdFMC using LTP (serial number onboarding)"""
    #    if not self.inventory_count(filter=f"serial:{self.module_params.get('serial')}") and not self.inventory_count(
    #        filter=f"name:{self.module_params.get('serial')}"
    #    ):
    #        ftd_device["larType"] = "CDG"
    #        ftd_device["name"] = self.module_params.get("device_name")
    #        ftd_device["serial"] = self.module_params.get("serial")
    #        if self.module_params.get("password"):  # Set the initial admin password
    #            ftd_device["sseDeviceSerialNumberRegistration"] = dict(
    #                initialProvisionData=(
    #                    base64.b64encode(f'{{"nkey": "{self.module_params.get("password")}"}}'.encode("ascii")).decode(
    #                        "ascii"
    #                    )
    #                ),
    #                sudiSerialNumber=self.module_params.get("serial"),
    #            )
    #        else:  # initial password has already been set by the CLI
    #            ftd_device["sseDeviceSerialNumberRegistration"] = dict(
    #                initialProvisionData=base64.b64encode('{"nkey":""}'.encode("ascii")).decode("ascii"),
    #                sudiSerialNumber=self.module_params.get("serial"),
    #            )
    #        ftd_device["sseEnabled"] = True
    #        new_ftd_device = CDORequests.post(
    #            self.http_session, f"https://{self.endpoint}", path=CDOAPI.DEVICES.value, data=ftd_device
    #        )
    #        ftd_specific_device = self.new_ftd_polling(new_ftd_device["uid"])
    #        new_ftd_device = self.get_device(new_ftd_device["uid"])
    #        CDORequests.put(
    #            self.http_session,
    #            f"https://{self.endpoint}",
    #            path=f"{CDOAPI.FTDS.value}/{ftd_specific_device['uid']}",
    #            data={"queueTriggerState": "SSE_CLAIM_DEVICE"},
    #        )  # Trigger device claiming
    #        return new_ftd_device
    #
    #    else:
    #        raise DuplicateObject(f"Device with serial number {self.module_params.get('serial')} exists in tenant")
