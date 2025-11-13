pip install openai

Suggested improvements: Add a queue to prevent the interface from blocking while waiting for a response. Parallel description generation. Coroutines don't work in odoo, meaning there's no asynchronous operation. But this can be done in parallel using a queue manager.