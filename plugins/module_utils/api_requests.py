# -*- coding: utf-8 -*-
#
# Apache License v2.0+ (see LICENSE or https://www.apache.org/licenses/LICENSE-2.0)

from __future__ import absolute_import, division, print_function

__metaclass__ = type

import requests
from enum import Enum
from functools import wraps
from .errors import DuplicateObject, APIError, DeviceNotFound, CredentialsFailure, InsufficientPrivileges

# fmt: off
# Remove for publishing....
import logging
logging.basicConfig()
logger = logging.getLogger('requests')
fh = logging.FileHandler('/tmp/requests.log')
fh.setLevel(logging.DEBUG)
logger.setLevel(logging.DEBUG)
logger.addHandler(fh)
logger.debug("requests logger started......")
# fmt: on


class CDORegions(Enum):
    """CDO API Endpoints by Region"""

    us = "edge.us.cdo.cisco.com"
    eu = "edge.eu.cdo.cisco.com"
    apj = "edge.apj.cdo.cisco.com"
    aus = "edge.aus.cdo.cisco.com"
    ind = "edge.in.cdo.cisco.com"


class CDOAPIWrapper(object):
    """This decorator class wraps all API methods of ths client and solves a number of issues. For example, if an
    object already exists when attempting to create an object, raise the custom error 'CDODuplicateDevice' and give
    the consumer the opportunity to ignore the error and carry on with other operations in their script.
    Note that the response from the API calls are a tuple. Example:
    """

    # Add handler for bad certificate
    def __call__(self, fn):
        @wraps(fn)
        def new_func(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except requests.HTTPError as ex:
                if ex.response.status_code == 404:
                    raise DeviceNotFound("404 Not Found")
                elif ex.response.status_code == 401:
                    raise CredentialsFailure("API Key was rejected by CDO API")
                elif ex.response.status_code == 403:
                    raise InsufficientPrivileges("User does not have sufficient privileges to perform this operation")
                elif ex.response.status_code in range(400, 600):
                    if "Duplicate" in ex.response.text:
                        raise DuplicateObject(ex.response.text)
                    else:
                        raise APIError(ex.response.text)

        return new_func


class CDORequests:
    @staticmethod
    def create_session(token: str, version: str) -> str:
        """Helper function to set the auth token and accept headers in the API request"""
        http_session = requests.Session()
        http_session.headers = {
            "Authorization": f"Bearer {token.strip()}",
            "Accept": "application/json",
            "Content-Type": "application/json",
            "User-Agent": f"AnsibleCDOModule/{version}",
        }
        return http_session

    @CDOAPIWrapper()
    @staticmethod
    def get(http_session: requests.Session, url: str, path: str = None, query: dict = None):
        """Given the CDO endpoint, path, and query, return the json payload from the API"""
        # TODO: convert dictionary of query to encoded string with safe values..
        # params = urllib.parse.quote(query.encode('utf-8'), safe='()/')
        uri = url if path is None else f"{url}/{path}"
        result = http_session.get(
            url=uri,
            headers=http_session.headers,
            params=query,
        )
        result.raise_for_status()
        if result.json():
            return result.json()
        # else:
        #     return result.text

    @CDOAPIWrapper()
    @staticmethod
    def post(http_session: requests.Session, url: str, path: str = None, data: dict = None, query: dict = None) -> str:
        """Given the CDO endpoint, path, and query, post the json data and return the json payload from the API"""
        uri = url if path is None else f"{url}/{path}"
        result = http_session.post(url=uri, params=query, json=data)
        logger.debug(f"data {data}")
        logger.debug(f"URL: {url}/{path}")
        logger.debug(f"request headers: {result.request.headers}")
        logger.debug(f"request body: {result.request.body}")

        logger.debug(f"reason: {result.reason}")
        logger.debug(f"POST RESULT: {result.text}")
        result.raise_for_status()
        if result.text and result.status_code in range(200, 300):
            return result.json()
        else:
            return

    @CDOAPIWrapper()
    @staticmethod
    def put(http_session: requests.Session, url: str, path: str = None, data: dict = None, query: dict = None) -> str:
        """Given the CDO endpoint, path, and query, return the json payload from the API"""
        uri = url if path is None else f"{url}/{path}"
        result = http_session.put(url=uri, headers=http_session.headers, params=query, json=data)
        result.raise_for_status()
        if result.text and result.status_code in range(200, 300):
            return result.json()
        else:
            return

    @CDOAPIWrapper()
    @staticmethod
    def delete(http_session: requests.Session, url: str, path: str = None) -> int:
        result = http_session.delete(url=f"{url}/{path}", headers=http_session.headers)
        result.raise_for_status()
        return result.status_code
