from odoo import models, fields

class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    openai_api_key = fields.Char(
        string="OpenAI API Key",
        config_parameter='product_gpt_description.openai_api_key',
        groups='base.group_system',
    )