from datetime import datetime
from dao.favorite_dao import FavoriteDao

class Favorite:
    def __init__(self, favoriteId=None, userId=None, itemId=None, addTime=None):
        self.favoriteId = favoriteId
        self.userId = userId
        self.itemId = itemId
        self.addTime = addTime or datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    @staticmethod
    def add_favorite(userId, itemId):
        dao = FavoriteDao()
        if dao.exists(userId, itemId):
            return False, '该商品已在收藏夹中'
        fav = Favorite(userId=userId, itemId=itemId)
        fav.favoriteId = dao.insert(fav)
        return True, '收藏成功'

    @staticmethod
    def remove_favorite(favoriteId):
        dao = FavoriteDao()
        return dao.delete(favoriteId)

    @staticmethod
    def remove_by_user_item(userId, itemId):
        dao = FavoriteDao()
        return dao.delete_by_user_item(userId, itemId)

    @staticmethod
    def get_favorites(userId):
        dao = FavoriteDao()
        return dao.find_by_user_id(userId)

    @staticmethod
    def is_favorite(userId, itemId):
        dao = FavoriteDao()
        return dao.exists(userId, itemId)
