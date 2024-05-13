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
from ansible_collections.cisco.cdo.plugins.module_utils._version import __version__
from ansible_collections.cisco.cdo.plugins.module_utils.users.users import Users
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
    USERS_ARGUMENT_SPEC,
    USERS_REQUIRED_ONE_OF,
    USERS_MUTUALLY_EXCLUSIVE,
    USERS_REQUIRED_IF
)
from ansible.module_utils.basic import AnsibleModule
# fmt: on


def main():
    result = dict(
        msg="", stdout="", stdout_lines=[], stderr="", stderr_lines=[], cdo=None, rc=0, failed=False, changed=False
    )
    module = AnsibleModule(
        argument_spec=USERS_ARGUMENT_SPEC,
        required_one_of=[USERS_REQUIRED_ONE_OF],
        mutually_exclusive=USERS_MUTUALLY_EXCLUSIVE,
        required_if=USERS_REQUIRED_IF,
    )
    endpoint = CDORegions[module.params.get("region")].value
    http_session = CDORequests.create_session(module.params.get("api_key"), __version__)

    # See plugins/module_utils/args_common.py for possible parameters for GET/ADD/DELETE Operations

    ###################################
    # GET Operations
    if module.params.get("get"):
        try:
            users_client = Users(module.params.get("get"), http_session, endpoint)
            if module.params.get("get").get("user_uid"):
                result["cdo"] = users_client.get_user()
            else:
                result["cdo"] = users_client.get_users()

            result["changed"] = False
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"

    ###################################
    # CREATE Operations
    if module.params.get("create"):
        try:
            users_client = Users(module.params.get("create"), http_session, endpoint)
            result["cdo"] = users_client.create_user()
            result["changed"] = True
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"

    ###################################
    # DELETE Operations
    if module.params.get("delete"):
        try:
            users_client = Users(module.params.get("delete"), http_session, endpoint)
            result["cdo"] = users_client.delete_user()
            result["changed"] = True
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"

    ###################################
    # Generate API Token
    if module.params.get("api_token"):
        if module.params.get("api_token").get("generate"):
            try:
                users_client = Users(module.params.get("api_token").get("generate"), http_session, endpoint)
                result["cdo"] = users_client.generate_api_token()
                result["changed"] = True
            except (CredentialsFailure, APIError) as e:
                result["stderr"] = f"ERROR: {e.message}"
        elif module.params.get("api_token").get("revoke"):
            try:
                users_client = Users(module.params.get("api_token").get("revoke"), http_session, endpoint)
                result["cdo"] = users_client.revoke_api_token()
                result["changed"] = True
            except (CredentialsFailure, APIError) as e:
                result["stderr"] = f"ERROR: {e.message}"
        elif "info" in module.params.get("api_token"):
            try:
                users_client = Users(module.params.get("api_token").get("info"), http_session, endpoint)
                result["cdo"] = users_client.token_info()
                result["changed"] = False
            except (CredentialsFailure, APIError) as e:
                result["stderr"] = f"ERROR: {e.message}"

    module.exit_json(**result)


if __name__ == "__main__":
    main()
