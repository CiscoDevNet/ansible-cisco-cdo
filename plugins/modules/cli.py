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
from ansible_collections.cisco.cdo.plugins.module_utils.cli.cli import CLI
from ansible_collections.cisco.cdo.plugins.module_utils._version import __version__
from ansible_collections.cisco.cdo.plugins.module_utils.errors import (APIError,CredentialsFailure, PollingError, PollingTimeOutError)
from ansible_collections.cisco.cdo.plugins.module_utils.args_common import (
    CLI_ARGUMENT_SPEC,
    CLI_REQUIRED_ONE_OF,
    CLI_MUTUALLY_EXCLUSIVE,
    CLI_REQUIRED_IF
)
from ansible.module_utils.basic import AnsibleModule
# fmt: on


def main():
    result = dict(
        msg="", stdout="", stdout_lines=[], stderr="", stderr_lines=[], cdo=None, rc=0, failed=False, changed=False
    )
    module = AnsibleModule(
        argument_spec=CLI_ARGUMENT_SPEC,
        required_one_of=[CLI_REQUIRED_ONE_OF],
        mutually_exclusive=CLI_MUTUALLY_EXCLUSIVE,
        required_if=CLI_REQUIRED_IF,
    )
    endpoint = CDORegions[module.params.get("region")].value
    http_session = CDORequests.create_session(module.params.get("api_key"), __version__)

    # See plugins/module_utils/args_common.py for possible parameters for GET/ADD/DELETE Operations

    ###################################
    # GET Operations
    if module.params.get("get_macros"):
        try:
            cli_client = CLI(module.params.get("get_macros"), http_session, endpoint)
            result["cdo"] = cli_client.get_macros()
            result["changed"] = False
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"
    elif module.params.get("get_macro"):
        try:
            cli_client = CLI(module.params.get("get_macro"), http_session, endpoint)
            result["cdo"] = cli_client.get_macro()
            result["changed"] = False
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"
        except (PollingError, PollingTimeOutError) as e:
            result["stderr"] = f"ERROR: {e.message}"
    elif module.params.get("exec_macro"):
        try:
            cli_client = CLI(module.params.get("exec_macro"), http_session, endpoint)
            result["cdo"] = cli_client.exec_macro()
            # TODO: show commands technically do not make changes...
            result["changed"] = module.params.get("exec_macro").get("config_change")
        except (CredentialsFailure, APIError) as e:
            result["stderr"] = f"ERROR: {e.message}"
    module.exit_json(**result)


if __name__ == "__main__":
    main()
