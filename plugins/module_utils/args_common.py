# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

#############################
# Common to all modules
COMMON_SPEC = {
    "api_key": {"required": True, "type": "str", "no_log": True},
    "region": {"default": "us", "choices": ["us", "eu", "apj"], "type": "str"},
}

#############################
# Inventory
INVENTORY_ARGUMENT_SPEC = COMMON_SPEC | {
    "get": {
        "type": "dict",
        "options": {
            "uid": {"type": "str"},
            "filter": {"type": "str"},
            "limit": {"type": "int", "default": 50},
            "offset": {"type": "int", "default": 0},
        },
    },
    "add": {
        "type": "dict",
        "options": {
            "ftd": {
                "type": "dict",
                "options": {
                    "device_name": {"required": True, "type": "str"},
                    "device_type": {"default": "CDFMC_MANAGED_FTD", "type": "str"},
                    "onboard_method": {"default": "cli", "choices": ["cli", "ltp"], "type": "str"},
                    "access_control_policy": {"default": "Default Access Control Policy", "type": "str"},
                    "is_virtual": {"default": False, "type": "bool"},
                    "license": {
                        "type": "list",
                        "choices": ["BASE", "THREAT", "URLFilter", "MALWARE", "CARRIER", "PLUS", "APEX", "VPNOnly"],
                        "default": ["BASE"],
                    },
                    "performance_tier": {
                        "choices": ["FTDv", "FTDv5", "FTDv10", "FTDv20", "FTDv30", "FTDv50", "FTDv100"],
                        "type": "str",
                    },
                    "serial": {"type": "str"},
                    "password": {"type": "str"},
                },
            },
            "asa": {
                "type": "dict",
                "options": {
                    "name": {"required": True, "type": "str"},
                    "device_address": {"required": True, "type": "str"},
                    "connector_type": {"type": "str", "choices": ["cdg", "sdc"], "default": "cdg"},
                    "connector_name": {"required": True, "type": "str"},
                    "username": {"required": True, "type": "str"},
                    "password": {"required": True, "type": "str"},
                    "ignore_certificate": {"default": False, "type": "bool"},
                },
            },
        },
    },
    "delete": {
        "type": "dict",
        "options": {
            "device_uid": {"required": True, "type": "str"},
            "device_type": {
                "required": True,
                "type": "str",
                "choices": ["ASA", "CDFMC_MANAGED_FTD", "IOS", "SSH_DEVICE", "GENERIC_DEVICE", "MERAKI_MX"],
            },
        },
    },
}

INVENTORY_REQUIRED_ONE_OF = ["get", "add", "delete"]
INVENTORY_MUTUALLY_EXCLUSIVE = []
INVENTORY_REQUIRED_TOGETHER = []
INVENTORY_REQUIRED_IF = [
    ("connector_type", "sdc", ("connector_name")),
]

#############################
# Users
USERS_ARGUMENT_SPEC = COMMON_SPEC | {
    "get": {
        "type": "dict",
        "options": {
            "filter": {"type": "str"},
            "limit": {"type": "int", "default": 50},
            "offset": {"type": "int", "default": 0},
            "user_uid": {"type": "str"},
        },
    },
    "create": {
        "type": "dict",
        "options": {
            "name": {"required": True, "type": "str"},
            "role": {
                "required": True,
                "type": "str",
                "choices": [
                    "ROLE_ADMIN",
                    "ROLE_SUPER_ADMIN",
                    "ROLE_READ_ONLY",
                    "ROLE_DEPLOY_ONLY",
                    "ROLE_EDIT_ONLY",
                    "ROLE_VPN_SESSIONS_MANAGER",
                ],
            },
            "api_only_user": {"default": False, "type": "bool"},
        },
    },
    "delete": {
        "type": "dict",
        "options": {
            "user_uid": {"required": True, "type": "str"},
        },
    },
    "api_token": {
        "type": "dict",
        "options": {
            "generate": {
                "type": "dict",
                "options": {
                    "api_user_id": {"required": True, "type": "str"},
                },
            },
            "revoke": {
                "type": "dict",
                "options": {
                    "api_user_id": {"required": True, "type": "str"},
                },
            },
            "info": {
                "type": "dict",
                "options": {},
            },
        },
    },
}

USERS_REQUIRED_ONE_OF = ["get", "create", "delete", "api_token"]
USERS_MUTUALLY_EXCLUSIVE = []
USERS_REQUIRED_TOGETHER = []
USERS_REQUIRED_IF = []

#############################
# Connectos
CONNECTORS_ARGUMENT_SPEC = COMMON_SPEC | {
    "get": {
        "type": "dict",
        "options": {
            "filter": {"type": "str"},
            "limit": {"type": "int", "default": 50},
            "offset": {"type": "int", "default": 0},
            "sdc_uid": {"type": "str"},
        },
    },
}

CONNECTORS_REQUIRED_ONE_OF = ["get"]
CONNECTORS_MUTUALLY_EXCLUSIVE = []
CONNECTORS_REQUIRED_TOGETHER = []
CONNECTORS_REQUIRED_IF = []

#############################
# Objects
OBJS_ARGUMENT_SPEC = COMMON_SPEC | {
    "get": {
        "type": "dict",
        "options": {
            "filter": {"type": "str"},
            "limit": {"type": "int", "default": 50},
            "offset": {"type": "int", "default": 0},
            "uid": {"type": "str"},
        },
    },
}

OBJS_REQUIRED_ONE_OF = ["get"]
OBJS_MUTUALLY_EXCLUSIVE = []
OBJS_REQUIRED_TOGETHER = []
OBJS_REQUIRED_IF = []

#############################
# cdfmc
CDFMC_ARGUMENT_SPEC = COMMON_SPEC | {
    "get": {
        "type": "dict",
        "options": {
            "query": {"type": "dict", "default": {"limit": 50, "offset": 0}},
            "fmc_api": {"type": "str", "required": True},
        },
    },
    "post": {
        "type": "dict",
        "options": {
            "query": {"type": "dict"},
            "fmc_api": {"type": "str", "required": True},
            "data": {"type": "dict"},
            "data_bulk": {"type": "list"},
        },
    },
    "delete": {
        "type": "dict",
        "options": {
            "fmc_api": {"type": "str", "required": True},
        },
    },
}

CDFMC_REQUIRED_ONE_OF = ["get", "post", "put", "delete"]
CDFMC_MUTUALLY_EXCLUSIVE = []
CDFMC_REQUIRED_TOGETHER = []
CDFMC_REQUIRED_IF = []

#############################
# CHANGELOGS
CHANGELOGS_ARGUMENT_SPEC = COMMON_SPEC | {
    "get": {
        "type": "dict",
        "options": {
            "search_text": "",
            "query": {"type": "dict", "default": {"limit": 50, "offset": 0}},
        },
    },
}

CHANGELOGS_REQUIRED_ONE_OF = ["get"]
CHANGELOGS_MUTUALLY_EXCLUSIVE = []
CHANGELOGS_REQUIRED_TOGETHER = []
CHANGELOGS_REQUIRED_IF = []

#############################
# CLI and Macros
CLI_ARGUMENT_SPEC = COMMON_SPEC | {
    "get_macros": {
        "type": "dict",
        "options": {
            "filter": {"type": "str"},
            "limit": {"type": "int", "default": 50},
            "offset": {"type": "int", "default": 0},
            "uid": {"type": "str"},
        },
    },
    "get_macro": {
        "type": "dict",
        "options": {
            "uid": {"type": "str"},
        },
    },
    "exec_macro": {
        "type": "dict",
        "options": {
            "uid": {"type": "str"},
            "parameters": {"required": True, "type": "dict"},
            "device_uids": {"required": True, "type": "list"},
            "config_change": {"required": True, "type": "bool"},
        },
    },
}

CLI_REQUIRED_ONE_OF = ["get_macros", "get_macro", "exec_macro"]
CLI_MUTUALLY_EXCLUSIVE = []
CLI_REQUIRED_TOGETHER = []
CLI_REQUIRED_IF = []
