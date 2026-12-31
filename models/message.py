from datetime import datetime
from dao.message_dao import MessageDao

class Message:
    def __init__(self, messageId=None, itemId=None, userId=None,
                 content='', leaveTime=None):
        self.messageId = messageId
        self.itemId = itemId
        self.userId = userId
        self.content = content
        self.leaveTime = leaveTime or datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    @staticmethod
    def add_message(itemId, userId, content):
        content = content.strip()
        if not content:
            return False, '留言内容不能为空'
        if len(content) > 200:
            return False, '留言内容不超过200字'
        msg = Message(itemId=itemId, userId=userId, content=content)
        dao = MessageDao()
        msg.messageId = dao.insert(msg)
        return True, '留言成功'

    @staticmethod
    def get_messages(itemId):
        dao = MessageDao()
        return dao.find_by_item_id(itemId)
