"""Register all connectors at import time."""
from app.connectors.email import EmailConnector
from app.connectors.instagram import InstagramConnector
from app.connectors.sms import SmsConnector
from app.connectors.telegram import TelegramConnector
from app.connectors.web_widget import WebWidgetConnector
from app.connectors.whatsapp import WhatsAppConnector
from app.connectors.outbound import register_connector

register_connector(TelegramConnector())
register_connector(WebWidgetConnector())
register_connector(SmsConnector())
register_connector(EmailConnector())
register_connector(WhatsAppConnector())
register_connector(InstagramConnector())
