# beA.expert API for Odoo CRM

This Odoo custom module integrates the **beA.expert API** directly into Odoo, allowing you to fetch, read, and manage your beA (besonderes elektronisches Anwaltspostfach) messages natively within your ERP system.

## Features
* **Native Integration:** Runs directly on Odoo's Python environment without needing external serverless middleware.
* **Automated Sync:** Includes a scheduled Cron job to fetch new messages automatically every hour.
* **Manual Sync:** Trigger a message fetch manually via the Odoo user interface.
* **Duplicate Prevention:** Automatically checks message IDs to ensure messages are not imported twice.

## Installation

1. Copy the `bea-expert-api-for-odoo-crm` (or `bea_expert`) folder into your Odoo `addons` directory.
2. Restart your Odoo server.
3. Log into Odoo, activate **Developer Mode** (Settings -> Activate the developer mode).
4. Navigate to **Apps**, click **Update Apps List**, and search for `beA.expert Connector`.
5. Click **Install**.

## Configuration

Before the connector can fetch messages, you must provide your beA.expert API credentials.

1. In Odoo (with Developer Mode active), go to **Settings > Technical > Parameters > System Parameters**.
2. Create the following parameters:
   * **Key:** `bea.sw_token_b64` | **Value:** *[Your base64 encoded P12 token string]*
   * **Key:** `bea.sw_pin` | **Value:** *[Your PIN]*
   * **Key:** `bea.api_host` | **Value:** *[The address of your beA.expert API access, with a `/` at the end]*
   * **Key:** `bea.bex_ident` | **Value:** *[Your bex-ident]*
   * **Key:** `bea.postbox_id` | **Value:** *[Postbox SAFE ID]* - optional; without it the Posteingang of the token's own postbox is fetched.

Instead of `bea.api_host` and `bea.bex_ident` you can put a file `private.config.ini` beside `models/bex_api.py` (section `[BEA_EXPERT_API]`, keys `HOST` and `BEX_IDENT`).

The module logs in with the "login without signature" of the beA.expert API: the software token and its PIN are sent to the API, which signs for you. Python packages needed on the Odoo server: `requests`, `cryptography`, `pycryptodomex`, `pycryptodome`, `asn1crypto`.

## Usage
Once configured, navigate to the new **beA.expert** app in your main Odoo menu. You can view all fetched messages in the list view, or click **Sync Now** to manually trigger an immediate import.

## Version

Module 1.1 with the beA.expert API library 3.0 (`models/bex_api.py` is the file of [bea-api-python](https://gitlab.com/beaexpert/bea-api-python), unchanged). Changes to 1.0: the library is imported under its real name, the Posteingang is found through the postbox list (the SAFE ID is not a folder id), API address and bex-ident can be configured, an error of the API no longer stops the Odoo worker.

Status: checked on 26.11.2026 with a simulated beA server and a stand-in for Odoo (login, postboxes, Posteingang, fetching and decrypting messages); not yet run inside a real Odoo system.

API documentation and subscription: [bea.expert/api/](https://bea.expert/api/)

## Licence

GPL-2.0 or BSD-3-Clause, at your option: see `LICENSE`.
