# Python 生鲜市场管理系统

一个完整的生鲜市场管理系统，包含商品管理、库存管理、订单管理、配送管理、会员系统、数据统计等功能。

## 技术栈

### 后端
- Python 3.12
- Flask + Flask-RESTful
- SQLAlchemy ORM
- JWT 认证
- MySQL 8.0
- Redis 7

### 前端
- Vue3 + Vite
- Element Plus
- Axios
- Pinia
- ECharts

### 部署
- Docker + Docker Compose
- Nginx

## 项目结构

```
生鲜市场/
├── backend/                 # 后端项目
│   ├── app.py              # Flask 主入口
│   ├── config.py           # 配置文件
│   ├── extensions.py       # 扩展初始化
│   ├── requirements.txt    # Python 依赖
│   ├── Dockerfile          # Docker 镜像构建
│   ├── models/             # 数据模型
│   │   ├── user.py        # 用户、角色、权限
│   │   ├── product.py     # 商品、分类、购物车
│   │   ├── order.py       # 订单、订单项
│   │   ├── inventory.py   # 库存日志
│   │   ├── delivery.py    # 配送
│   │   └── coupon.py      # 优惠券、积分、配置
│   ├── routes/             # API 路由
│   │   ├── auth.py        # 认证
│   │   ├── user.py        # 用户
│   │   ├── product.py     # 商品
│   │   ├── category.py    # 分类
│   │   ├── cart.py        # 购物车
│   │   ├── order.py       # 订单
│   │   ├── inventory.py   # 库存
│   │   ├── delivery.py    # 配送
│   │   ├── coupon.py      # 优惠券
│   │   ├── member.py      # 会员
│   │   ├── statistics.py  # 统计
│   │   ├── review.py      # 评论
│   │   ├── favorite.py    # 收藏
│   │   └── config.py      # 系统配置
│   └── utils/              # 工具函数
│       ├── response.py    # 统一响应
│       ├── decorators.py  # 装饰器
│       └── helpers.py     # 辅助函数
├── frontend/               # 前端项目
│   ├── src/
│   │   ├── views/         # 页面组件
│   │   ├── components/    # 通用组件
│   │   ├── layout/        # 布局组件
│   │   ├── stores/        # Pinia 状态
│   │   ├── router/        # 路由配置
│   │   ├── api/           # API 接口
│   │   └── utils/         # 工具函数
│   ├── Dockerfile
│   └── nginx.conf
├── database/               # 数据库
│   └── init.sql           # 初始化 SQL
├── docker-compose.yml      # Docker Compose 配置
└── README.md
```

## 功能模块

### 1. 用户登录注册
- JWT 登录认证
- RBAC 权限管理
- 密码加密存储
- 手机号登录
- 修改密码

### 2. 生鲜商品管理
- 商品分类（水果、蔬菜、海鲜、肉类、冷冻食品、乳制品）
- 商品新增/编辑/删除
- 商品上下架
- 商品搜索和筛选
- 图片上传
- Excel 批量导入

### 3. 库存管理
- 商品入库/出库
- 自动扣减库存
- 库存预警
- 临期商品提醒
- 损耗统计
- 库存流水查询

### 4. 购物车
- 加入购物车
- 数量修改
- 删除商品
- 自动计算总价

### 5. 订单系统
- 创建订单
- 模拟支付
- 订单详情
- 订单退款
- 订单评价
- 小票打印

### 6. 配送系统
- 配送员接单
- 配送状态更新
- 配送路线
- 配送统计

### 7. 会员系统
- 积分系统
- 会员等级（普通、白银、黄金、钻石）
- 优惠券
- 余额充值
- 消费记录

### 8. 数据统计
- 销售额统计
- 热销商品排行
- 用户增长趋势
- 商户收益统计
- 配送效率统计
- ECharts 可视化图表

## 系统角色

### 超级管理员
- 管理所有数据
- 管理员工
- 查看销售数据
- 系统配置

### 商户/摊主
- 发布商品
- 管理库存
- 处理订单
- 查看收益

### 配送员
- 查看配送订单
- 更新配送状态
- 查看配送路线

### 用户/顾客
- 浏览商品
- 下单购买
- 收藏商品
- 查看订单
- 会员积分

## 快速开始

### 方式一：Docker 部署（推荐）

```bash
# 1. 克隆项目
cd 生鲜市场

# 2. 启动所有服务
docker-compose up -d

# 3. 查看服务状态
docker-compose ps

# 4. 查看日志
docker-compose logs -f backend
docker-compose logs -f frontend
```

访问地址：
- 前端：http://localhost
- 后端 API：http://localhost:5000
- API 文档：http://localhost:5000/api/docs

### 方式二：本地开发

#### 1. 安装依赖

```bash
# 后端
cd backend
pip install -r requirements.txt

# 前端
cd frontend
npm install
```

#### 2. 配置数据库

创建 MySQL 数据库并导入初始化数据：

```sql
CREATE DATABASE fresh_market DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE fresh_market;
SOURCE database/init.sql;
```

#### 3. 启动服务

```bash
# 启动后端（端口 5000）
cd backend
python app.py

# 启动前端（端口 5173）
cd frontend
npm run dev
```

#### 4. 访问系统

- 前端：http://localhost:5173
- 后端 API：http://localhost:5000
- API 文档：http://localhost:5000/api/docs

## 默认账号

| 角色 | 用户名 | 密码 |
|------|--------|------|
| 超级管理员 | admin | 123456 |
| 商户 | merchant1 | 123456 |
| 商户 | merchant2 | 123456 |
| 配送员 | delivery1 | 123456 |
| 普通用户 | user1 | 123456 |

## API 接口

### 认证接口
- `POST /api/v1/auth/login` - 登录
- `POST /api/v1/auth/register` - 注册
- `POST /api/v1/auth/logout` - 退出
- `POST /api/v1/auth/password/change` - 修改密码
- `GET /api/v1/auth/userinfo` - 获取用户信息

### 商品接口
- `GET /api/v1/products` - 商品列表
- `GET /api/v1/products/:id` - 商品详情
- `POST /api/v1/products` - 创建商品
- `PUT /api/v1/products/:id` - 更新商品
- `DELETE /api/v1/products/:id` - 删除商品
- `PUT /api/v1/products/:id/status` - 上下架
- `POST /api/v1/products/:id/image` - 上传图片
- `POST /api/v1/products/import` - 批量导入

### 订单接口
- `GET /api/v1/orders` - 订单列表
- `GET /api/v1/orders/:id` - 订单详情
- `POST /api/v1/orders` - 创建订单
- `POST /api/v1/orders/:id/pay` - 支付订单
- `POST /api/v1/orders/:id/cancel` - 取消订单
- `POST /api/v1/orders/:id/refund` - 退款
- `POST /api/v1/orders/:id/review` - 评价订单

### 其他接口
- 购物车、库存、配送、会员、统计、评论、收藏、系统配置等

## 数据库设计

主要数据表：
- `users` - 用户表
- `roles` - 角色表
- `permissions` - 权限表
- `products` - 商品表
- `categories` - 分类表
- `carts` - 购物车表
- `orders` - 订单表
- `order_items` - 订单明细表
- `inventory_logs` - 库存日志表
- `deliveries` - 配送表
- `coupons` - 优惠券表
- `user_coupons` - 用户优惠券表
- `reviews` - 评论表
- `favorites` - 收藏表
- `points_logs` - 积分记录表
- `system_configs` - 系统配置表

## 配置说明

### 后端配置 (.env)

```env
FLASK_APP=app.py
FLASK_ENV=development
SECRET_KEY=your-secret-key
DATABASE_URL=mysql+pymysql://root:111111@localhost:3306/fresh_market?charset=utf8mb4
REDIS_URL=redis://localhost:6379/0
JWT_SECRET_KEY=your-jwt-secret-key
JWT_ACCESS_TOKEN_EXPIRES=3600
```

### 前端配置 (.env.development)

```env
VITE_API_BASE_URL=http://localhost:5000/api/v1
```

## 常见问题

### 1. 数据库连接失败
- 确认 MySQL 服务已启动
- 检查数据库用户名和密码
- 确认数据库已创建

### 2. Redis 连接失败
- 确认 Redis 服务已启动
- 检查 Redis 配置

### 3. 端口被占用
- 修改 docker-compose.yml 中的端口映射
- 或停止占用端口的进程

## 许可证

MIT License
"# shenxianchaoshi" 
