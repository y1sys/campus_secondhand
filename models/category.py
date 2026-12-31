from dao.category_dao import CategoryDao

class Category:
    def __init__(self, categoryId=None, categoryName='', description=''):
        self.categoryId = categoryId
        self.categoryName = categoryName
        self.description = description

    @staticmethod
    def add(name, description):
        if not name:
            return False, '分类名称不能为空'
        dao = CategoryDao()
        cat = Category(categoryName=name, description=description)
        cat.categoryId = dao.insert(cat)
        return True, '添加成功'

    @staticmethod
    def modify(categoryId, name, description):
        if not name:
            return False, '分类名称不能为空'
        dao = CategoryDao()
        cat = Category(categoryId=categoryId, categoryName=name, description=description)
        return dao.update(cat), '修改成功'

    @staticmethod
    def delete(categoryId):
        dao = CategoryDao()
        if dao.count_items(categoryId) > 0:
            return False, '该分类下存在商品，无法删除'
        return dao.delete(categoryId), '删除成功'

    @staticmethod
    def get_all():
        dao = CategoryDao()
        rows = dao.find_all()
        return [Category.from_row(r) for r in rows]

    @classmethod
    def from_row(cls, row):
        return cls(**row)
