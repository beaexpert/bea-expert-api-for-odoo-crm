from odoo import models, fields, api
import logging

# The beA.expert API library: bex_api.py, version 3.0, the same file as in
# https://gitlab.com/beaexpert/bea-api-python
from . import bex_api

# the debug output of the library contains tokens and keys: keep it out of the Odoo log
bex_api.__DEBUG__ = False

_logger = logging.getLogger(__name__)


def _configure_api(host, bex_ident):
    """Address and bex-ident of the beA.expert API from the Odoo System Parameters.
    Without them the library uses the file private.config.ini beside bex_api.py."""
    if host and bex_ident:
        setattr(bex_api, "__config", {"BEA_EXPERT_API": {"HOST": host, "BEX_IDENT": bex_ident}})


def _sender_name(msg):
    sender = getattr(msg, 'sender', None)
    for field in ('displayName', 'name', 'surname'):
        value = getattr(sender, field, '')
        if value:
            return value
    return 'Unknown'


class BeaMessage(models.Model):
    _name = 'bea.message'
    _description = 'beA.expert Message'
    _order = 'create_date desc'

    name = fields.Char(string='Message ID', required=True, readonly=True)
    subject = fields.Char(string='Subject', readonly=True)
    sender_name = fields.Char(string='Sender', readonly=True)
    
    @api.model
    def fetch_bea_messages(self):
        """Cron job or manual trigger to fetch messages from beA.expert."""
        
        # Retrieve configuration from Odoo System Parameters
        # (Settings -> Technical -> System Parameters)
        config = self.env['ir.config_parameter'].sudo()
        sw_token_b64 = config.get_param('bea.sw_token_b64')
        sw_pin = config.get_param('bea.sw_pin')
        postbox_id = config.get_param('bea.postbox_id')

        if not all([sw_token_b64, sw_pin]):
            _logger.error("beA credentials are not fully configured in System Parameters.")
            return False

        _configure_api(config.get_param('bea.api_host'), config.get_param('bea.bex_ident'))

        token = None
        try:
            # Step 1: Login (the software token and its PIN are sent to the beA.expert API, which signs for you)
            token, safe_id, session_key = bex_api.bex_login("", sw_pin, sw_token_b64)

            # Step 2: Find the Posteingang (INBOX) of the postbox; without bea.postbox_id the own postbox
            token, postboxes = bex_api.bea_get_postboxes(token)
            postbox_id = postbox_id or safe_id
            folder_id = next((f.id for b in postboxes if b.postboxSafeId == postbox_id
                              for f in b.folder if f.type == 'INBOX'), None)
            if not folder_id:
                _logger.error("beA postbox %s not found or it has no Posteingang.", postbox_id)
                return False

            # Step 3: Fetch folder overview
            token, messages_struct = bex_api.bea_get_folderoverview(token, folder_id, session_key)
            
            # Step 4: Process and save to Odoo database
            if messages_struct:
                for msg in messages_struct:
                    # Avoid duplicates
                    existing = self.search([('name', '=', msg.messageId)])
                    if not existing:
                        self.create({
                            'name': msg.messageId,
                            'subject': getattr(msg, 'decSubject', 'No Subject'),
                            'sender_name': _sender_name(msg)
                        })
                        _logger.info(f"beA Message {msg.messageId} imported successfully.")

            return True

        except (Exception, SystemExit) as e:
            # the library ends with exit() when the API answers with an error: never let that stop the Odoo worker
            _logger.error(f"Failed to fetch beA messages: {type(e).__name__} {str(e)}")
            return False

        finally:
            # Step 5: Logout
            if token:
                try:
                    bex_api.bea_logout(token)
                except (Exception, SystemExit):
                    pass
