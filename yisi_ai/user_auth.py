
class UserAuth:
    def __init__(self):
        self.boyfriend_account = "shaoxinyu"
        self.boyfriend_password = "shaoxinyu520"
        self.current_user = None
        self.is_boyfriend = False
        
        # 用户数据库
        self.users = {
            "shaoxinyu": "shaoxinyu520",  # 男友账户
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
        self.is_boyfriend = (account == self.boyfriend_account)
        return True

    def logout(self):
        """用户登出"""
        self.current_user = None
        self.is_boyfriend = False

    def is_logged_in(self) -> bool:
        """检查是否有用户登录"""
        return self.current_user is not None

    def is_boyfriend_logged_in(self) -> bool:
        """检查是否是男友登录"""
        return self.is_boyfriend
