
import os
import sys

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

# 启动新API
from yisi_api_new import app

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)
