# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from enum import Enum

API_PREFIX = "api/rest"


class CDOAPI(Enum):
    DEVICES = f"{API_PREFIX}/v1/inventory/devices"
    CONNECTORS = f"{API_PREFIX}/v1/connectors/sdcs"
    ASAS = f"{API_PREFIX}/v1/inventory/devices/asas"
    CDFMC_PROXY = f"{API_PREFIX}/v1/cdfmc"
    FTDS = f"{API_PREFIX}/v1/inventory/devices/ftds"
    USERS = f"{API_PREFIX}/v1/users"
    TOKEN = f"{API_PREFIX}/v1/token"
    OBJS = f"{API_PREFIX}/v0/objects"
    CHANGELOGS = f"{API_PREFIX}/v1/changelogs"
    MACROS = f"{API_PREFIX}/v1/cli/macros"
    CLI_EXEC = f"{API_PREFIX}/v1/inventory/devices/asas/cli"
    CLI_RESULTS = f"{API_PREFIX}/v1/cli/results"

    # Below to be refactored
    SVCS = "aegis/rest/v1/services"
    WORKSET = f"{SVCS}/common/workingset"
    FMC = f"{SVCS}/fmc/appliance"
    LARS = f"{SVCS}/targets/proxies"
    ASA_CONFIG = f"{SVCS}/asa/configs"
    SPECIFIC_DEVICE = "aegis/rest/v1/device/{uid}/specific-device"  # {UID} with be replaced when using
    FMC_ACCESS_POLICY = "fmc/api/fmc_config/v1/domain/{domain_uid}/policy/accesspolicies"  # {domain_uid} when using
    DEPLOY = f"{SVCS}/targets/device-changelog"
    JOBS = f"{SVCS}/state-machines/jobs"
