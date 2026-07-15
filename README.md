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
2. Create the following three parameters:
   * **Key:** `bea.sw_token_b64` | **Value:** *[Your base64 encoded P12 token string]*
   * **Key:** `bea.sw_pin` | **Value:** *[Your PIN]*
   * **Key:** `bea.postbox_id` | **Value:** *[Your Postbox SAFE ID]*

## Usage
Once configured, navigate to the new **beA.expert** app in your main Odoo menu. You can view all fetched messages in the list view, or click **Sync Now** to manually trigger an immediate import.
