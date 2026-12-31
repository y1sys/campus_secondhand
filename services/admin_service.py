from dao.user_dao import UserDao
from dao.item_dao import ItemDao
from dao.category_dao import CategoryDao
from models.category import Category

class AdminService:
    @staticmethod
    def ban_user(userId):
        dao = UserDao()
        return dao.update_status(userId, '封禁')

    @staticmethod
    def unban_user(userId):
        dao = UserDao()
        return dao.update_status(userId, '正常')

    @staticmethod
    def delete_item(itemId):
        from dao.message_dao import MessageDao
        msg_dao = MessageDao()
        msg_dao.delete_by_item_id(itemId)
        dao = ItemDao()
        return dao.delete(itemId)

    @staticmethod
    def manage_category(action, category_data):
        if action == 'add':
            return Category.add(category_data.get('name'), category_data.get('description'))
        elif action == 'modify':
            return Category.modify(category_data.get('categoryId'), category_data.get('name'), category_data.get('description'))
        elif action == 'delete':
            return Category.delete(category_data.get('categoryId'))
        return False, '未知操作'

    @staticmethod
    def get_statistics():
        item_dao = ItemDao()
        user_dao = UserDao()
        cat_dao = CategoryDao()
        return {
            'total_items': item_dao.count(),
            'total_users': user_dao.count(),
            'category_stats': item_dao.count_by_category()
        }

    @staticmethod
    def get_all_users():
        dao = UserDao()
        return dao.find_all()

    @staticmethod
    def get_all_items():
        dao = ItemDao()
        return dao.find_all()
