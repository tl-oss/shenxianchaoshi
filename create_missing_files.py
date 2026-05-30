import os

files_to_create = [
    ('frontend/src/views/login/index.vue', '''<script setup>
import Login from './Login.vue'
</script>

<template>
  <Login />
</template>
'''),
    ('frontend/src/views/error/404.vue', '''<template>
  <div class="error-page">
    <h1>404</h1>
    <p>页面不存在</p>
    <el-button type="primary" @click="$router.push('/')">返回首页</el-button>
  </div>
</template>

<style scoped>
.error-page {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  height: 100vh;
}
.error-page h1 {
  font-size: 100px;
  color: #f56c6c;
  margin: 0;
}
.error-page p {
  font-size: 24px;
  color: #909399;
  margin: 20px 0;
}
</style>
'''),
    ('frontend/src/views/dashboard/index.vue', '''<script setup>
import Dashboard from './Dashboard.vue'
</script>

<template>
  <Dashboard />
</template>
'''),
    ('frontend/src/views/product/list.vue', '''<script setup>
import ProductList from './ProductList.vue'
</script>

<template>
  <ProductList />
</template>
'''),
    ('frontend/src/views/product/category.vue', '''<script setup>
import CategoryList from './CategoryList.vue'
</script>

<template>
  <CategoryList />
</template>
'''),
    ('frontend/src/views/order/list.vue', '''<script setup>
import OrderList from './OrderList.vue'
</script>

<template>
  <OrderList />
</template>
'''),
    ('frontend/src/views/order/detail.vue', '''<script setup>
import OrderDetail from './OrderDetail.vue'
</script>

<template>
  <OrderDetail />
</template>
'''),
    ('frontend/src/views/cart/index.vue', '''<template>
  <div class="cart-page">
    <h1>购物车</h1>
    <el-empty description="购物车为空" />
  </div>
</template>

<style scoped>
.cart-page {
  padding: 20px;
}
</style>
'''),
    ('frontend/src/views/user/list.vue', '''<script setup>
import UserList from './UserList.vue'
</script>

<template>
  <UserList />
</template>
'''),
    ('frontend/src/views/user/profile.vue', '''<template>
  <div class="profile-page">
    <h1>个人中心</h1>
    <el-empty description="个人中心页面" />
  </div>
</template>

<style scoped>
.profile-page {
  padding: 20px;
}
</style>
''')
]

for file_path, content in files_to_create:
    full_path = os.path.join('e:\\zhuomian\\生鲜市场', file_path.replace('/', os.sep))
    os.makedirs(os.path.dirname(full_path), exist_ok=True)
    
    if not os.path.exists(full_path):
        with open(full_path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'Created: {file_path}')
    else:
        print(f'Exists: {file_path}')

print('Done!')
