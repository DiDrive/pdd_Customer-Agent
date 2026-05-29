# chat_history.py - thread-safe message recorder
import threading
from datetime import datetime
from PyQt6.QtCore import QObject, pyqtSignal

class ChatMessage:
    def __init__(self, shop_id, customer_uid, customer_name=''):
        self.shop_id = shop_id
        self.customer_uid = customer_uid
        self.customer_name = customer_name
        self.timestamp = datetime.now()
        self.customer_msg = None
        self.bot_reply = None
        self.handler_name = ''
        self.status = 'pending'

class ChatHistoryStore(QObject):
    message_updated = pyqtSignal(str, str, dict)
    _instance = None
    _lock = threading.Lock()

    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._init = False
        return cls._instance

    def __init__(self):
        if self._init: return
        super().__init__()
        self._messages = {}
        self._lock = threading.Lock()
        self._init = True

    def record_customer_message(self, shop_id, customer_uid, content, customer_name=''):
        msg = ChatMessage(shop_id, customer_uid, customer_name)
        msg.customer_msg = content
        with self._lock:
            self._messages.setdefault(shop_id, []).append(msg)
        self.message_updated.emit(shop_id, customer_uid, self._to_dict(msg))
        return msg

    def record_bot_reply(self, msg, reply, handler_name='', success=True):
        msg.bot_reply = reply
        msg.handler_name = handler_name
        msg.status = 'replied' if success else 'failed'
        self.message_updated.emit(msg.shop_id, msg.customer_uid, self._to_dict(msg))

    def get_messages(self, shop_id, limit=50):
        with self._lock:
            return [self._to_dict(m) for m in self._messages.get(shop_id, [])[-limit:]]

    def _to_dict(self, msg):
        return dict(shop_id=msg.shop_id, customer_uid=msg.customer_uid,
                   customer_name=msg.customer_name, timestamp=msg.timestamp.strftime('%H:%M:%S'),
                   customer_msg=msg.customer_msg, bot_reply=msg.bot_reply,
                   handler_name=msg.handler_name, status=msg.status)

chat_history = ChatHistoryStore()