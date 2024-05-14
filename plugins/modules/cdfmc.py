# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)


from __future__ import absolute_import, division, print_function

__metaclass__ = type

DOCUMENTATION = r"""
module: users
short_description: >-
  This module is to read, add, and delete users from a tenant in Cisco Defense Orchestrator (CDO).
description: >-
  This module is to read, add, and delete users from a tenant in Cisco Defense Orchestrator (CDO).
author: Aaron Hackney (@aaronhackney)
requirements:
  - requests
  - dataclasses-json
  """
EXAMPLES = r""" """

# fmt: off
from ansible_collections.cisco.cdo.plugins.module_utils.api_requests import CDORegions, CDORequests
from ansible_collections.cisco.cdo.plugins.module_utils.cdfmc.cdfmc import CdFMC
from ansible_collections.cisco.cdo.plugins.module_utils._version import __version__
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
    CDFMC_ARGUMENT_SPEC,
    CDFMC_REQUIRED_ONE_OF,
    CDFMC_MUTUALLY_EXCLUSIVE,
    CDFMC_REQUIRED_IF
)
from ansible.module_utils.basic import AnsibleModule
# fmt: on


def main():
    result = dict(
        msg="", stdout="", stdout_lines=[], stderr="", stderr_lines=[], cdo=None, rc=0, failed=False, changed=False
    )
    module = AnsibleModule(
        argument_spec=CDFMC_ARGUMENT_SPEC,
        required_one_of=[CDFMC_REQUIRED_ONE_OF],
        mutually_exclusive=CDFMC_MUTUALLY_EXCLUSIVE,
        required_if=CDFMC_REQUIRED_IF,
    )
    endpoint = CDORegions[module.params.get("region")].value
    http_session = CDORequests.create_session(module.params.get("api_key"), __version__)

    # See plugins/module_utils/args_common.py for possible parameters for GET/ADD/DELETE Operations

    ###################################
    # GET Operations
    if module.params.get("get"):
        try:
            cdfmc_client = CdFMC(module.params.get("get"), http_session, endpoint)
            result["cdo"] = cdfmc_client.cdfmc_get()
            result["changed"] = False
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"

    ###################################
    # POST Operations
    if module.params.get("post"):
        try:
            cdfmc_client = CdFMC(module.params.get("post"), http_session, endpoint)
            result["cdo"] = cdfmc_client.cdfmc_post()
            result["changed"] = True
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"
    ###################################
    # PUT Operations

    ###################################
    # DELETE Operations
    if module.params.get("delete"):
        try:
            cdfmc_client = CdFMC(module.params.get("delete"), http_session, endpoint)
            result["cdo"] = cdfmc_client.cdfmc_delete()
            result["changed"] = True
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"

    module.exit_json(**result)


if __name__ == "__main__":
    main()
