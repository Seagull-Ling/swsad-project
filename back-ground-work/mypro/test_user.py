import os
import sys
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'mypro.settings')
django.setup()

from users.models import User

print("=" * 60)
print("检查用户账户")
print("=" * 60)

users = User.objects.all()
print(f"\n现有用户数: {users.count()}")

for u in users:
    print(f"   - 用户名: {u.user_name}, 邮箱: {u.email}")

# 创建测试用户（如果不存在）
if not User.objects.filter(user_name='test').exists():
    print("\n创建测试用户: test / test123")
    user = User(
        user_name='test',
        email='test@example.com',
        password='test123'
    )
    user.save()
    print("测试用户创建成功!")
else:
    print("\n测试用户已存在")

print("\n" + "=" * 60)
print("完成")
print("=" * 60)
