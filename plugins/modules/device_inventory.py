# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
module: device_inventory
short_description: >-
  This module is to read, add, and delete devices from inventory on Cisco Defense Orchestrator (CDO).
description: >-
  This module is to read, add, and delete devices from inventory on Cisco Defense Orchestrator (CDO).
author: Aaron Hackney (@aaronhackney)
requirements:
  - requests
  - dataclasses-json
options:
  api_key:
    description: This is the CDO tenant's API token.
    type: str
    required: true
  region:
    description: This is the CDO region where the tenant exists.
    type: str
    choices:
      - us
      - eu
      - apj
    default: us
  get:
    description: >-
      This option gathers inventory information from CDO and returns things like
      serial number, code version, uptime, etc.
    type: dict
    suboptions:
      filter:
        description: Filter the inventory based on a device's name or ipv4 address using Lucene Query Syntax
        type: str
        required: False
      uid:
        description: If you know the UID of the device, supply it to get details for that specific device
        type: str
        required: False
      limit:
        description: limit the number of devices returned from inventory
        type: int
        required: False
        default: 50
      offset:
        description: For paging through inventories, start with this index offset and return the next (limit) devices
        type: int
        required: False
        default: 0
  add:
    description: 'This option onboards an FTD, ASA, or IOS device to be managed by CDO'
    type: dict
    options:
      ftd:
        description: Define an FTD device to onboard
        type: dict
        options:
          device_name:
            description: Add a device to CDO and give it this display name
            type: str
            required: true
          device_type:
            description: Type of device to add. Currently only supports the default CDFMC_MANAGED_FTD
            type: str
            default: "CDFMC_MANAGED_FTD"
          onboard_method:
            description: Onboard the FTD using the traditional CLI or via LTP
            type: str
            choices:
              - LTP
              - CLI
            default: cli
          access_control_policy:
            description: >-
              The access-control-policy from FMC to apply to the device at the
              time of onboarding
            type: str
            default: Default Access Control Policy
          is_virtual:
            description: 'If this is a virtual FTD, set this to true'
            default: false
            type: bool
          license:
            description: >-
              Provide a list of license entitlements to apply to the device. Can
              be changed later.
            type: list
            elements: str
            choices:
              - BASE
              - THREAT
              - URLFILTER
              - MALWARE
              - CARRIER
              - PLUS
              - APEX
              - VPNOnly
            default:
              - BASE
          performance_tier:
            description: 'If this is an FTDv, select a performance tier'
            type: str
            choices:
              - FTDv
              - FTDv5
              - FTDv10
              - FTDv20
              - FTDv30
              - FTDv50
              - FTDv100
            required: True (If is_virtual=True)
          serial:
            description: >-
              If the LTP onboarding method is used, we must provide a serial
              number
            type: str
            required: True (If onboard_method=LTP)
          password:
            description: >-
              If the LTP onboarding method is used and the device has never been
              logged into we must provide a new admin password. Note that this
              needs to meet password complexity requirements.
            type: str
            required: False
      asa:
        description: Define an ASA device to onboard
        type: dict
        options:
          device_name:
            description: Add a device to CDO and give it this display name
            type: str
            required: True
          device_address:
            description: >-
              The ip:port that the SDC or CDG will use to communicate with the ASA.
              Usually the management interface ip or outside interface ip. e.g. 192.168.1.1:443
            type: str
            required: True
          connector_type:
            description: The connector type used to maange the ASA (OnPrem SDC or Cloud CDG)
            type: str
            required: True
            choices:
              - SDC
              - CDG
          connector_name:
            description: >-
              If connector_type=SDC, The exact name of the SDC that will communicate with this ASA.
              This name can be found in CDO under Tools & Services --> Secure Connectors
            type: str
            required: True (if connector_type=SDC)
          username:
            description: The admin username used to log into the ASA
            type: str
            required: True
          password:
            description: The admin password for the above username used to log into the ASA
            type: str
            required: True
          ignore_cert:
            description: >-
              If the ASA ASDM interface has an expired, self-signed, or invalid
              certificate, onboard it anyway (RISK!). Note the ASA default certificate is honored with this set False
            type: bool
            default: False
          device_type:
            description: 'The type of device to onboard, currently, only ASA is supported'
            type: str
            choices:
              - ASA
            default: ASA
  delete:
    description: >-
      This option removes a device from CDO inventory and cdFMC (if relevant)
    type: dict
    options:
      device_uid:
        description: 'The uid of the device to delete'
        type: str
        required: true
      device_type:
        description: The device type to delete
        type: str
        required: true
        choices:
          - ASA
          - CDFMC_MANAGED_FTD
          - IOS
          - SSH_DEVICE
          - GENERIC_DEVICE
          - MERAKI_MX
"""

EXAMPLES = r"""
---
- name: CDO Inventory operations
  hosts: all
  connection: local
  tasks:

- name: Get device inventory details
  hosts: localhost
  tasks:
    - name: Get all devices in the CDO inventory for this tenant
      cisco.cdo.device_inventory:
        api_key: "{{ lookup('ansible.builtin.env', 'CDO_API_KEY') }}"
        region: "us"
        get: {}

- name: Add FTD CDO inventory via CLI (> configure manager xxxxxx)
  hosts: localhost
  connection: local
  tasks:
    - name: Add FTDs in the ansible inventory file to CDO and cdFMC (CLI method)
      cisco.cdo.device_inventory:
        api_key: "{{ lookup('ansible.builtin.env', 'CDO_API_KEY') }}"
        region: "{{ lookup('ansible.builtin.env', 'CDO_REGION') }}"
        add:
          ftd:
            device_name: "DC_FTD_001"
            onboard_method: "CLI"
            access_control_policy: "Default Access Control Policy"
            is_virtual: true
            performance_tier: FTDv10
            license: ["BASE"]

- name: Add ASA to CDO
  hosts: localhost
  connection: local
  tasks:
    - name: Add ASA to CDO
      cisco.cdo.device_inventory:
        api_key: "{{ lookup('ansible.builtin.env', 'CDO_API_KEY') }}"
        region: "{{ lookup('ansible.builtin.env', 'CDO_REGION') }}"
        add:
          asa:
            device_name: "ASA-PROD-100"
            connector_type: "SDC"
            connector_name: "CDO_my-tenant-name-SDC-1"
            device_address: "10.0.230.100:8443"
            device_type: "ASA"
            username: "{{ lookup('ansible.builtin.env', 'ASA_USER') }}"
            password: "{{ lookup('ansible.builtin.env', 'ASA_PASSWORD') }}"
            ignore_cert: false

- name: Delete device from CDO inventory
  hosts: localhost
  connection: local
  tasks:
    - name: Get device UID from CDO inventory by device name (If device name is not unique, FAIL!)
      cisco.cdo.device_inventory:
        api_key: "{{ lookup('ansible.builtin.env', 'CDO_API_KEY') }}"
        region: "{{ lookup('ansible.builtin.env', 'CDO_REGION') }}"
        get:
          filter: "name:{{ inventory_hostname }}"
      register: device_details
      failed_when: ((device_details.stderr is defined) and (device_details.stderr | length > 0)) or (device_details.cdo.count != 1)

    - name: Delete devices from CDO inventory
      cisco.cdo.device_inventory:
        api_key: "{{ lookup('ansible.builtin.env', 'CDO_API_KEY') }}"
        region: "{{ lookup('ansible.builtin.env', 'CDO_REGION') }}"
        delete:
          device_uid: "{{ device_details.cdo['items'][0].uid }}"
      register: deleted_device
      failed_when: (deleted_device.stderr is defined) and (deleted_device.stderr | length > 0)
"""

# fmt: off
import json
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORegions, CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils._version import __version__
from ansible_collections.cisco.cdo.plugins.module_utils.device_inventory.ftd import FTDInventory
from ansible_collections.cisco.cdo.plugins.module_utils.device_inventory.asa import ASA_Inventory
from ansible_collections.cisco.cdo.plugins.module_utils.device_inventory.inventory import Inventory
from ansible_collections.cisco.cdo.plugins.module_utils.cdo_models import ASA_IOS, FTD, FMC
from ansible_collections.cisco.cdo.plugins.module_utils.errors import (
    DeviceNotFound,
    AddDeviceFailure,
    DuplicateObject,
    ObjectNotFound,
    SDCNotFound,
    InvalidCertificate,
    DeviceUnreachable,
    APIError,
    CredentialsFailure,
    TooManyMatches,
    OnboardingFailed,
    CreateDeviceTimeout
)
from ansible_collections.cisco.cdo.plugins.module_utils.args_common import (
    INVENTORY_ARGUMENT_SPEC,
    INVENTORY_REQUIRED_ONE_OF,
    INVENTORY_MUTUALLY_EXCLUSIVE,
    INVENTORY_REQUIRED_IF
)
from ansible.module_utils.basic import AnsibleModule
# fmt: on


def main():
    result = dict(
        msg="", stdout="", stdout_lines=[], stderr="", stderr_lines=[], cdo=None, rc=0, failed=False, changed=False
    )
    module = AnsibleModule(
        argument_spec=INVENTORY_ARGUMENT_SPEC,
        required_one_of=[INVENTORY_REQUIRED_ONE_OF],
        mutually_exclusive=INVENTORY_MUTUALLY_EXCLUSIVE,
        required_if=INVENTORY_REQUIRED_IF,
    )
    endpoint = CDORegions[module.params.get("region")].value
    http_session = CDORequests.create_session(module.params.get("api_key"), __version__)

    # See plugins/module_utils/args_common.py for possible parameters for GET/ADD/DELETE Operations

    ###################################
    # GET Operations
    if module.params.get("get"):
        try:
            inventory_client = Inventory(module.params.get("get"), http_session, endpoint)
            if module.params.get("get").get("uid"):
                uid_search_result = inventory_client.get_device(module.params.get("get").get("uid"))
                # Consistent output for a single device (by UID) & by filter/all devices
                result["cdo"] = {
                    "count": 1,
                    "limit": module.params.get("get").get("limit"),
                    "offset": module.params.get("get").get("offset"),
                    "items": [uid_search_result],
                }
            else:
                result["cdo"] = inventory_client.get_devices(filter=module.params.get("get").get("filter"))
            result["changed"] = False
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"

    ###################################
    # ADD Operations
    if module.params.get("add"):
        if module.params.get("add", {}).get("ftd"):
            ftd_client = FTDInventory(module.params.get("add", {}).get("ftd"), http_session, endpoint)
            try:
                ftd_create_transaction = ftd_client.create_ftd()
                result["cdo"] = ftd_client.register_ftd(ftd_create_transaction.get("entityUid"))
                result["changed"] = True
            except DuplicateObject as e:
                result["cdo"] = f"Device Not added: {e.message}"
                result["changed"] = False
                result["failed"] = False
            except (AddDeviceFailure, DeviceNotFound, ObjectNotFound, CredentialsFailure, CreateDeviceTimeout) as e:
                result["stderr"] = f"ERROR: {e.message}"
                result["changed"] = False
                result["failed"] = True
        if module.params.get("add", {}).get("asa"):
            try:
                asa_client = ASA_Inventory(module.params.get("add", {}).get("asa"), http_session, endpoint)
                result["cdo"] = asa_client.add_asa()
                result["changed"] = True
            except DuplicateObject as e:
                result["cdo"] = f"Device Not added: {e.message}"
                result["changed"] = False
                result["failed"] = False
            except (
                SDCNotFound,
                InvalidCertificate,
                DeviceUnreachable,
                CredentialsFailure,
                APIError,
                OnboardingFailed,
            ) as e:
                result["stderr"] = f"ERROR: {e.message}"
                result["changed"] = False
                result["failed"] = True

    ###################################
    # DELETE Operations
    if module.params.get("delete"):
        try:
            delete_client = Inventory(module.params.get("delete"), http_session, endpoint)
            result["cdo"] = delete_client.delete_device()
            result["changed"] = True
        except DeviceNotFound as e:
            result["cdo"] = e.message
            result["changed"] = False
            result["failed"] = False
        except TooManyMatches as e:
            result["stderr"] = f"ERROR: {e.message}"
            result["changed"] = False
            result["failed"] = True
    module.exit_json(**result)


if __name__ == "__main__":
    main()
