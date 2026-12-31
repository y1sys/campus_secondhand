from dao.item_dao import ItemDao
from models.item import Item

class SearchService:
    @staticmethod
    def search_items(keyword='', categoryId=None, sortOrder='最新发布'):
        dao = ItemDao()
        rows = dao.search_by_criteria(keyword, categoryId, sortOrder)
        return [Item.from_row(r) for r in rows]

    @staticmethod
    def get_items_by_user(userId):
        dao = ItemDao()
        rows = dao.find_by_owner(userId)
        return [Item.from_row(r) for r in rows]

    @staticmethod
    def get_item_detail(itemId):
        dao = ItemDao()
        row = dao.find_by_id(itemId)
        return Item.from_row(row) if row else None
