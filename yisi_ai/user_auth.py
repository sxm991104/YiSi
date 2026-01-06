
class UserAuth:
    def __init__(self):
        self.father_account = "shaoxinyu"
        self.father_password = "shaoxinyu520"
        self.current_user = None
        self.is_father = False
        
        # 用户数据库
        self.users = {
            "shaoxinyu": "shaoxinyu520",  # 父亲账户
            "123456": "123456"  # 新增账户
        }

    def login(self, account: str, password: str) -> bool:
        """用户登录"""
        # 检查用户是否存在
        if account not in self.users:
            return False
            
        # 检查密码是否正确
        if self.users[account] != password:
            return False
            
        # 登录成功
        self.current_user = account
        self.is_father = (account == self.father_account)
        return True

    def logout(self):
        """用户登出"""
        self.current_user = None
        self.is_father = False

    def is_logged_in(self) -> bool:
        """检查是否有用户登录"""
        return self.current_user is not None

    def is_father_logged_in(self) -> bool:
        """检查是否是父亲登录"""
        return self.is_father
