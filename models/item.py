from datetime import datetime
from dao.item_dao import ItemDao

class Item:
    def __init__(self, itemId=None, title='', price=0.0, condition='',
                 description='', imagePath='', status='在售',
                 publishTime=None, ownerId=None, categoryId=None):
        self.itemId = itemId
        self.title = title
        self.price = price
        self.condition = condition
        self.description = description
        self.imagePath = imagePath
        self.status = status
        self.publishTime = publishTime or datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        self.ownerId = ownerId
        self.categoryId = categoryId

    @staticmethod
    def create(item_data):
        title = item_data.get('title', '').strip()
        price = item_data.get('price', 0)
        condition = item_data.get('condition', '')
        description = item_data.get('description', '')
        imagePath = item_data.get('imagePath', '')
        ownerId = item_data.get('ownerId')
        categoryId = item_data.get('categoryId')

        if not title or len(title) > 50:
            return None, '标题不能为空且不超过50字'
        try:
            price = float(price)
            if price < 0:
                return None, '价格不能为负数'
        except ValueError:
            return None, '价格必须为数字'
        if not condition:
            return None, '请选择新旧程度'
        if not categoryId:
            return None, '请选择商品分类'

        item = Item(
            title=title,
            price=price,
            condition=condition,
            description=description,
            imagePath=imagePath,
            status='在售',
            ownerId=ownerId,
            categoryId=categoryId
        )
        dao = ItemDao()
        item.itemId = dao.insert(item)
        return item, '发布成功'

    @staticmethod
    def update_item(itemId, item_data):
        dao = ItemDao()
        row = dao.find_by_id(itemId)
        if not row:
            return False, '商品不存在'
        item = Item(**row)
        item.title = item_data.get('title', item.title).strip()
        item.price = float(item_data.get('price', item.price))
        item.condition = item_data.get('condition', item.condition)
        item.description = item_data.get('description', item.description)
        item.imagePath = item_data.get('imagePath', item.imagePath)
        item.categoryId = item_data.get('categoryId', item.categoryId)
        return dao.update(item), '修改成功'

    @staticmethod
    def remove(itemId):
        dao = ItemDao()
        return dao.delete(itemId)

    @staticmethod
    def search(keyword='', categoryId=None, sortOrder='最新发布'):
        dao = ItemDao()
        rows = dao.search_by_criteria(keyword, categoryId, sortOrder)
        return [Item.from_row(r) for r in rows]

    @classmethod
    def from_row(cls, row):
        return cls(**row)
