import hashlib
from dao.user_dao import UserDao

class User:
    def __init__(self, userId=None, studentId='', userName='', password='',
                 contact='', role='user', status='正常'):
        self.userId = userId
        self.studentId = studentId
        self.userName = userName
        self.password = password
        self.contact = contact
        self.role = role
        self.status = status

    @staticmethod
    def _hash_password(password):
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def register(studentId, userName, password, contact):
        if not studentId or len(studentId) < 4:
            return False, '学号/工号格式错误，至少4位'
        if not userName:
            return False, '姓名不能为空'
        if not password or len(password) < 6:
            return False, '密码长度至少6位'
        dao = UserDao()
        if dao.find_by_student_id(studentId):
            return False, '该学号/工号已注册'
        user = User(
            studentId=studentId,
            userName=userName,
            password=User._hash_password(password),
            contact=contact,
            role='user',
            status='正常'
        )
        user.userId = dao.insert(user)
        return True, '注册成功'

    @staticmethod
    def login(studentId, password):
        if not studentId or not password:
            return None, '账号和密码不能为空'
        dao = UserDao()
        row = dao.find_by_student_id(studentId)
        if not row:
            return None, '账号不存在'
        if row['status'] == '封禁':
            return None, '账号已被封禁，请联系管理员'
        if row['password'] != User._hash_password(password):
            return None, '密码错误'
        user = User(**row)
        return user, '登录成功'

    def update_info(self, userName=None, contact=None, password=None):
        dao = UserDao()
        if userName is not None:
            self.userName = userName
        if contact is not None:
            self.contact = contact
        if password is not None and len(password) >= 6:
            self.password = self._hash_password(password)
        return dao.update(self)

    @classmethod
    def from_row(cls, row):
        return cls(**row)
