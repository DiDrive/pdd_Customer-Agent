# chat_panel.py - real-time chat message display widget
from PyQt6.QtCore import Qt, pyqtSlot
from PyQt6.QtWidgets import QWidget, QVBoxLayout, QScrollArea, QLabel, QFrame, QHBoxLayout, QSizePolicy
from PyQt6.QtGui import QFont
from qfluentwidgets import BodyLabel, CaptionLabel, CardWidget, ScrollArea
from .chat_history import chat_history

class ChatBubble(QFrame):
    def __init__(self, text, is_bot=False, timestamp='', sender_name='', parent=None):
        super().__init__(parent)
        self.setObjectName('ChatBubble')
        layout = QVBoxLayout(self)
        layout.setContentsMargins(8, 4, 8, 4)
        layout.setSpacing(2)
        # Header row: sender + time
        header = QHBoxLayout()
        name_label = BodyLabel(sender_name or ('AI' if is_bot else 'Customer'))
        name_label.setFont(QFont('Microsoft YaHei', 8, QFont.Weight.Bold))
        time_label = CaptionLabel(timestamp)
        time_label.setStyleSheet('color: #999;')
        header.addWidget(name_label)
        header.addStretch()
        header.addWidget(time_label)
        layout.addLayout(header)
        # Message content
        msg_label = BodyLabel(text)
        msg_label.setWordWrap(True)
        msg_label.setFont(QFont('Microsoft YaHei', 10))
        layout.addWidget(msg_label)
        # Style
        if is_bot:
            self.setStyleSheet('ChatBubble { background: #e3f2fd; border-radius: 8px; border: 1px solid #bbdefb; }')
        else:
            self.setStyleSheet('ChatBubble { background: #f5f5f5; border-radius: 8px; border: 1px solid #e0e0e0; }')

class ChatPanel(QWidget):
    def __init__(self, shop_id='', parent=None):
        super().__init__(parent)
        self.shop_id = shop_id
        self._setup_ui()
        chat_history.message_updated.connect(self._on_message)

    def set_shop_id(self, shop_id):
        self.shop_id = str(shop_id)
        self._refresh()

    def _setup_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)
        # Title
        title = BodyLabel('Chat History')
        title.setFont(QFont('Microsoft YaHei', 12, QFont.Weight.Bold))
        layout.addWidget(title)
        layout.addSpacing(8)
        # Scrollable message list
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setStyleSheet('QScrollArea { border: 1px solid #e0e0e0; border-radius: 4px; background: white; }')
        self.msg_container = QWidget()
        self.msg_layout = QVBoxLayout(self.msg_container)
        self.msg_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.msg_layout.setSpacing(4)
        self.msg_layout.setContentsMargins(8, 8, 8, 8)
        self.scroll.setWidget(self.msg_container)
        layout.addWidget(self.scroll, 1)
        # Empty state
        self.empty_label = BodyLabel('No messages yet')
        self.empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_label.setStyleSheet('color: #999; padding: 20px;')
        self.msg_layout.addWidget(self.empty_label)

    @pyqtSlot(str, str, dict)
    def _on_message(self, shop_id, customer_uid, data):
        if str(shop_id) != str(self.shop_id):
            return
        self._add_or_update_bubble(data)

    def _add_or_update_bubble(self, data):
        # Remove empty label if present
        if self.empty_label.isVisible():
            self.empty_label.hide()
        # Check if this is an update to an existing message
        customer_msg = data.get('customer_msg')
        bot_reply = data.get('bot_reply')
        ts = data.get('timestamp', '')
        if customer_msg:
            bubble = ChatBubble(customer_msg, is_bot=False, timestamp=ts, sender_name=data.get('customer_name', 'Customer'))
            self.msg_layout.addWidget(bubble)
        if bot_reply:
            handler = data.get('handler_name', '')
            sender = 'AI Reply' if not handler else f'AI ({handler})'
            bubble = ChatBubble(bot_reply, is_bot=True, timestamp=ts, sender_name=sender)
            self.msg_layout.addWidget(bubble)
        # Auto-scroll to bottom
        from PyQt6.QtCore import QTimer
        QTimer.singleShot(50, lambda: self.scroll.verticalScrollBar().setValue(
            self.scroll.verticalScrollBar().maximum()))

    def _refresh(self):
        # Clear and reload from history
        while self.msg_layout.count():
            item = self.msg_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.msg_layout.addWidget(self.empty_label)
        self.empty_label.show()
        msgs = chat_history.get_messages(self.shop_id)
        for data in msgs:
            self._add_or_update_bubble(data)