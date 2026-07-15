from odoo import models, fields, api
from odoo.exceptions import UserError
import logging

# Import the local beA API script
from . import bea_api

_logger = logging.getLogger(__name__)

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

        if not all([sw_token_b64, sw_pin, postbox_id]):
            _logger.error("beA credentials are not fully configured in System Parameters.")
            return False

        try:
            # Step 1: Login
            token, safe_id, session_key = bea_api.bex_login("", sw_pin, sw_token_b64)
            
            # Step 2: Fetch folder overview
            folder_token, messages_struct = bea_api.bea_get_folderoverview(token, postbox_id, session_key)
            
            # Step 3: Process and save to Odoo database
            if messages_struct:
                for msg in messages_struct:
                    # Avoid duplicates
                    existing = self.search([('name', '=', msg.messageId)])
                    if not existing:
                        self.create({
                            'name': msg.messageId,
                            'subject': getattr(msg, 'decSubject', 'No Subject'),
                            'sender_name': getattr(msg, 'sender', 'Unknown')
                        })
                        _logger.info(f"beA Message {msg.messageId} imported successfully.")
                        
            # Step 4: Logout
            bea_api.bea_logout(token)
            
        except Exception as e:
            _logger.error(f"Failed to fetch beA messages: {str(e)}")
