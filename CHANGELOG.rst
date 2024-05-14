==================================
Cisco CDO Collection Release Notes
==================================
.. contents:: Topics

v0.1.0
======

New Modules
-----------
- inventory - list CDO device inventory for ASA, IOS, FTD, FMC, and cdFMC
- add_asa_ios - Add ASA and IOS devices to CDO
- add_ftd - Add FTD devices to CDO using both "configure manager" cli method and low touch provisioning
- delete - delete devices from CDO and cdFMC, including, ASA, IOS, and FTD devices

v0.1.2
======
- Moved all inventory function into the inventory module and updated the argument spec
- Updated the sample playbooks in /docs

v0.2.0
======
- Breaking Change: Reworked onboarding and inventory
- See new sample playbooks and sample inventory
- Updated the sample playbooks in /docs

New Modules
-----------
- deploy - view and deploy staged ASA changes per device

v0.2.1
======
- Added error handling for an invalid API key to pass back to a playbook

v0.2.2
======
- Bugfix adding LTP device with no password caused an error in a CDO workflow
- Updated LTP sample playbook to add password if it is in inventory else none

v0.2.3
======
- Documentation corrections

v0.2.4
======
- Fixed an issue where onboarding an LTP firewall could result in a 404 error

v0.2.5
======
- Fixed idempotence with add ftd/asa device_inventory module (Issue #19)

v0.2.6
======
- Added molecule integration testing
- Changed module output from [stdout] to [cdo] (See sample playbooks in docs)
- removed jmsepath from requirements
- added dataclasses-json to requirements
- refined inventory output fields
- Bug fixes

v0.3.0
======
- Breaking changes "gather" verb moved to "get"
- Refactored to new CDO Public API
- Temporarily removed FTD LTP onboarding (Pending CDO Public API Support)
- Temporarily removed deploy module (Pending CDO Public API Support)
- Added users module to add/change/delete CDO users and api keys
- Added cdFMC proxy module to send API commands to cdFMC
- Added connectors module to get information on sdc connectors
