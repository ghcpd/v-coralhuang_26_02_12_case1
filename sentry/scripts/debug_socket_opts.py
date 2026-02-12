import logging
from sentry_sdk import Client
logging.basicConfig(level=logging.DEBUG)
print('creating client')
Client('https://123abc@example.com/123', socket_options={'socket':'options'})
print('created')
