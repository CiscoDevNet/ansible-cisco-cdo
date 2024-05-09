# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

from enum import Enum

API_PREFIX = "api/rest/v1"


class CDOAPI(Enum):
    DEVICES = f"{API_PREFIX}/inventory/devices"
    CONNECTORS = f"{API_PREFIX}/connectors/sdcs"
    ASAS = f"{API_PREFIX}/inventory/devices/asas"
    CDFMC_PROXY = f"{API_PREFIX}/cdfmc"
    FTDS = f"{API_PREFIX}/inventory/devices/ftds"

    # Below to be refactored
    SVCS = "aegis/rest/v1/services"
    WORKSET = f"{SVCS}/common/workingset"
    FMC = f"{SVCS}/fmc/appliance"
    OBJS = f"{SVCS}/targets/objects"
    LARS = f"{SVCS}/targets/proxies"
    ASA_CONFIG = f"{SVCS}/asa/configs"
    SPECIFIC_DEVICE = "aegis/rest/v1/device/{uid}/specific-device"  # {UID} with be replaced when using
    FMC_ACCESS_POLICY = "fmc/api/fmc_config/v1/domain/{domain_uid}/policy/accesspolicies"  # {domain_uid} when using
    DEPLOY = f"{SVCS}/targets/device-changelog"
    JOBS = f"{SVCS}/state-machines/jobs"
    CLI_EXECUTIONS = f"{SVCS}/cli/executions"
