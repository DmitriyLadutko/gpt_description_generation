from odoo import models, fields, _
from odoo.exceptions import ValidationError
import logging

_logger = logging.getLogger(__name__)

try:
    import openai
except ValidationError:
    openai = None

class ProductTemplate(models.Model):
    _inherit = 'product.template'

    gpt_prompt = fields.Text(string="GPT Prompt")
    gpt_language = fields.Selection(selection=[('ru','Russian'),('en','English')], string="Language", default='ru')

    def action_generate_description(self):
        for product in self:
            if not product.gpt_prompt:
                continue

            api_key = self.env['ir.config_parameter'].sudo().get_param('product_gpt_description.openai_api_key')
            if not api_key:
                raise ValidationError(_("OpenAI API key is not configured. Go to Settings → GPT Settings."))

            if openai is None:
                raise ValidationError(_("openai Python package is not installed on the server."))

            openai.api_key = api_key

            system_msg = "Ты — опытный маркетолог. Пиши краткое и привлекательное описание товара для карточки товара."
            if product.gpt_language == 'en':
                system_msg = "You are a marketing copywriter. Produce a short attractive product description."

            user_prompt = product.gpt_prompt
            # Build messages
            messages = [
                {"role": "system", "content": system_msg},
                {"role": "user", "content": user_prompt},
            ]
            # Call OpenAI ChatCompletion (compatibility: try ChatCompletion then fallback to Completion)
            try:
                resp = openai.ChatCompletion.create(
                    model="gpt-4o-mini",
                    messages=messages,
                    temperature=0.8,
                    max_tokens=400,
                )
                content = resp['choices'][0]['message']['content']
            except ValidationError as e:
                _logger.exception("OpenAI request failed")
                # Try older Completion API (best-effort)
                try:
                    resp = openai.Completion.create(
                        model="text-davinci-003",
                        prompt=product.gpt_prompt,
                        max_tokens=300,
                        temperature=0.8,
                    )
                    content = resp['choices'][0]['text']
                except ValidationError as e2:
                    _logger.exception("Fallback OpenAI request failed")
                    raise ValidationError(_("Failed to call OpenAI API: %s") % (e2,))

            # Save generated description
            product.description = content.strip()