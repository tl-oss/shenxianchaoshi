-- 设置字符集和SQL模式
SET NAMES utf8mb4;
SET FOREIGN_KEY_CHECKS = 0;
SET SQL_MODE = 'ALLOW_INVALID_DATES,NO_ENGINE_SUBSTITUTION';

-- 创建数据库
CREATE DATABASE IF NOT EXISTS fresh_market DEFAULT CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;

USE fresh_market;

-- 角色表
CREATE TABLE IF NOT EXISTS roles (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '角色ID',
    name VARCHAR(50) NOT NULL UNIQUE COMMENT '角色名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '角色编码',
    description VARCHAR(255) COMMENT '角色描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色表';

-- 权限表
CREATE TABLE IF NOT EXISTS permissions (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '权限ID',
    name VARCHAR(100) NOT NULL COMMENT '权限名称',
    code VARCHAR(100) NOT NULL UNIQUE COMMENT '权限编码',
    resource VARCHAR(100) COMMENT '资源类型',
    action VARCHAR(50) COMMENT '操作类型',
    description VARCHAR(255) COMMENT '权限描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_code (code),
    INDEX idx_resource (resource)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='权限表';

-- 角色权限关联表
CREATE TABLE IF NOT EXISTS role_permissions (
    id INT PRIMARY KEY AUTO_INCREMENT,
    role_id INT NOT NULL COMMENT '角色ID',
    permission_id INT NOT NULL COMMENT '权限ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE CASCADE,
    FOREIGN KEY (permission_id) REFERENCES permissions(id) ON DELETE CASCADE,
    UNIQUE KEY uk_role_permission (role_id, permission_id),
    INDEX idx_role_id (role_id),
    INDEX idx_permission_id (permission_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='角色权限关联表';

-- 用户表
CREATE TABLE IF NOT EXISTS users (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '用户ID',
    username VARCHAR(50) NOT NULL UNIQUE COMMENT '用户名',
    password VARCHAR(255) NOT NULL COMMENT '密码',
    phone VARCHAR(20) UNIQUE COMMENT '手机号',
    email VARCHAR(100) UNIQUE COMMENT '邮箱',
    nickname VARCHAR(50) COMMENT '昵称',
    avatar VARCHAR(255) COMMENT '头像',
    role_id INT COMMENT '角色ID',
    status TINYINT DEFAULT 1 COMMENT '状态: 1-正常, 0-禁用',
    points INT DEFAULT 0 COMMENT '会员积分',
    level INT DEFAULT 1 COMMENT '会员等级: 1-普通, 2-白银, 3-黄金, 4-钻石',
    balance DECIMAL(10,2) DEFAULT 0.00 COMMENT '账户余额',
    address TEXT COMMENT '收货地址',
    last_login_at TIMESTAMP NULL COMMENT '最后登录时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (role_id) REFERENCES roles(id) ON DELETE SET NULL,
    INDEX idx_username (username),
    INDEX idx_phone (phone),
    INDEX idx_role_id (role_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户表';

-- 商品分类表
CREATE TABLE IF NOT EXISTS categories (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '分类ID',
    name VARCHAR(50) NOT NULL COMMENT '分类名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '分类编码',
    parent_id INT DEFAULT 0 COMMENT '父分类ID',
    icon VARCHAR(255) COMMENT '分类图标',
    sort_order INT DEFAULT 0 COMMENT '排序',
    status TINYINT DEFAULT 1 COMMENT '状态: 1-启用, 0-禁用',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    INDEX idx_parent_id (parent_id),
    INDEX idx_code (code),
    INDEX idx_sort (sort_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商品分类表';

-- 商品表
CREATE TABLE IF NOT EXISTS products (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '商品ID',
    name VARCHAR(100) NOT NULL COMMENT '商品名称',
    category_id INT NOT NULL COMMENT '分类ID',
    merchant_id INT COMMENT '商户ID',
    image VARCHAR(255) COMMENT '商品图片',
    images TEXT COMMENT '多图片JSON',
    original_price DECIMAL(10,2) NOT NULL COMMENT '原价',
    discount_price DECIMAL(10,2) COMMENT '折扣价',
    stock INT DEFAULT 0 COMMENT '库存数量',
    weight DECIMAL(10,2) COMMENT '重量',
    unit VARCHAR(20) COMMENT '单位: 斤, 个, 袋等',
    shelf_life INT COMMENT '保质期(天)',
    production_date DATE COMMENT '生产日期',
    origin VARCHAR(100) COMMENT '产地',
    description TEXT COMMENT '商品描述',
    is_recommended TINYINT DEFAULT 0 COMMENT '是否推荐: 1-是, 0-否',
    status TINYINT DEFAULT 1 COMMENT '状态: 1-上架, 0-下架',
    sales_count INT DEFAULT 0 COMMENT '销量',
    view_count INT DEFAULT 0 COMMENT '浏览量',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (category_id) REFERENCES categories(id),
    FOREIGN KEY (merchant_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_category_id (category_id),
    INDEX idx_merchant_id (merchant_id),
    INDEX idx_status (status),
    INDEX idx_is_recommended (is_recommended),
    INDEX idx_sales (sales_count),
    INDEX idx_name (name)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商品表';

-- 购物车表
CREATE TABLE IF NOT EXISTS carts (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '购物车ID',
    user_id INT NOT NULL COMMENT '用户ID',
    product_id INT NOT NULL COMMENT '商品ID',
    quantity INT DEFAULT 1 COMMENT '数量',
    selected TINYINT DEFAULT 1 COMMENT '是否选中: 1-是, 0-否',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY uk_user_product (user_id, product_id),
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='购物车表';

-- 订单表
CREATE TABLE IF NOT EXISTS orders (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '订单ID',
    order_no VARCHAR(32) NOT NULL UNIQUE COMMENT '订单编号',
    user_id INT NOT NULL COMMENT '用户ID',
    merchant_id INT COMMENT '商户ID',
    total_amount DECIMAL(10,2) NOT NULL COMMENT '订单总金额',
    discount_amount DECIMAL(10,2) DEFAULT 0.00 COMMENT '优惠金额',
    actual_amount DECIMAL(10,2) NOT NULL COMMENT '实付金额',
    points_used INT DEFAULT 0 COMMENT '使用积分',
    coupon_id INT COMMENT '优惠券ID',
    status TINYINT DEFAULT 1 COMMENT '订单状态: 1-待付款, 2-待配送, 3-配送中, 4-已完成, 5-已取消, 6-已退款',
    payment_status TINYINT DEFAULT 0 COMMENT '支付状态: 0-未支付, 1-已支付',
    payment_time TIMESTAMP NULL COMMENT '支付时间',
    payment_method VARCHAR(50) COMMENT '支付方式',
    receiver_name VARCHAR(50) COMMENT '收货人姓名',
    receiver_phone VARCHAR(20) COMMENT '收货人电话',
    receiver_address TEXT COMMENT '收货地址',
    remark TEXT COMMENT '订单备注',
    cancel_reason TEXT COMMENT '取消原因',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (user_id) REFERENCES users(id),
    FOREIGN KEY (merchant_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_order_no (order_no),
    INDEX idx_user_id (user_id),
    INDEX idx_merchant_id (merchant_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单表';

-- 订单明细表
CREATE TABLE IF NOT EXISTS order_items (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '明细ID',
    order_id INT NOT NULL COMMENT '订单ID',
    product_id INT NOT NULL COMMENT '商品ID',
    product_name VARCHAR(100) NOT NULL COMMENT '商品名称快照',
    product_image VARCHAR(255) COMMENT '商品图片快照',
    price DECIMAL(10,2) NOT NULL COMMENT '单价',
    quantity INT NOT NULL COMMENT '数量',
    subtotal DECIMAL(10,2) NOT NULL COMMENT '小计',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id),
    INDEX idx_order_id (order_id),
    INDEX idx_product_id (product_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='订单明细表';

-- 库存日志表
CREATE TABLE IF NOT EXISTS inventory_logs (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '日志ID',
    product_id INT NOT NULL COMMENT '商品ID',
    operator_id INT COMMENT '操作人ID',
    type TINYINT NOT NULL COMMENT '类型: 1-入库, 2-出库, 3-盘点, 4-损耗',
    change_quantity INT NOT NULL COMMENT '变动数量',
    before_quantity INT NOT NULL COMMENT '变动前数量',
    after_quantity INT NOT NULL COMMENT '变动后数量',
    unit_price DECIMAL(10,2) COMMENT '单价',
    total_price DECIMAL(10,2) COMMENT '总价',
    reason VARCHAR(255) COMMENT '变动原因',
    batch_no VARCHAR(50) COMMENT '批次号',
    production_date DATE COMMENT '生产日期',
    expiry_date DATE COMMENT '过期日期',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (operator_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_product_id (product_id),
    INDEX idx_type (type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='库存日志表';

-- 配送表
CREATE TABLE IF NOT EXISTS deliveries (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '配送ID',
    order_id INT NOT NULL UNIQUE COMMENT '订单ID',
    delivery_no VARCHAR(32) NOT NULL UNIQUE COMMENT '配送单号',
    delivery_person_id INT COMMENT '配送员ID',
    status TINYINT DEFAULT 1 COMMENT '配送状态: 1-待接单, 2-待取货, 3-配送中, 4-已完成, 5-已取消',
    pickup_time TIMESTAMP NULL COMMENT '取货时间',
    delivery_time TIMESTAMP NULL COMMENT '送达时间',
    estimated_time TIMESTAMP NULL COMMENT '预计送达时间',
    current_location VARCHAR(255) COMMENT '当前位置',
    delivery_fee DECIMAL(10,2) DEFAULT 0.00 COMMENT '配送费',
    distance DECIMAL(10,2) COMMENT '配送距离(公里)',
    remark TEXT COMMENT '配送备注',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE CASCADE,
    FOREIGN KEY (delivery_person_id) REFERENCES users(id) ON DELETE SET NULL,
    INDEX idx_delivery_no (delivery_no),
    INDEX idx_delivery_person_id (delivery_person_id),
    INDEX idx_status (status),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='配送表';

-- 优惠券表
CREATE TABLE IF NOT EXISTS coupons (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '优惠券ID',
    name VARCHAR(100) NOT NULL COMMENT '优惠券名称',
    code VARCHAR(50) NOT NULL UNIQUE COMMENT '优惠券码',
    type TINYINT NOT NULL COMMENT '类型: 1-满减券, 2-折扣券, 3-无门槛',
    value DECIMAL(10,2) NOT NULL COMMENT '面值/折扣值',
    min_amount DECIMAL(10,2) DEFAULT 0.00 COMMENT '最低使用金额',
    total_count INT DEFAULT 0 COMMENT '发放总量',
    used_count INT DEFAULT 0 COMMENT '已使用数量',
    start_time DATETIME NOT NULL COMMENT '开始时间',
    end_time DATETIME NOT NULL COMMENT '结束时间',
    user_level INT DEFAULT 1 COMMENT '适用会员等级',
    status TINYINT DEFAULT 1 COMMENT '状态: 1-启用, 0-禁用',
    description TEXT COMMENT '使用说明',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    INDEX idx_code (code),
    INDEX idx_type (type),
    INDEX idx_status (status),
    INDEX idx_time (start_time, end_time)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='优惠券表';

-- 用户优惠券表
CREATE TABLE IF NOT EXISTS user_coupons (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '用户ID',
    coupon_id INT NOT NULL COMMENT '优惠券ID',
    order_id INT COMMENT '使用订单ID',
    status TINYINT DEFAULT 1 COMMENT '状态: 1-未使用, 2-已使用, 3-已过期',
    used_time TIMESTAMP NULL COMMENT '使用时间',
    expire_time DATETIME NOT NULL COMMENT '过期时间',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (coupon_id) REFERENCES coupons(id),
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_coupon_id (coupon_id),
    INDEX idx_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='用户优惠券表';

-- 评论表
CREATE TABLE IF NOT EXISTS reviews (
    id INT PRIMARY KEY AUTO_INCREMENT COMMENT '评论ID',
    order_id INT NOT NULL COMMENT '订单ID',
    order_item_id INT NOT NULL COMMENT '订单明细ID',
    product_id INT NOT NULL COMMENT '商品ID',
    user_id INT NOT NULL COMMENT '用户ID',
    rating TINYINT NOT NULL COMMENT '评分: 1-5星',
    content TEXT COMMENT '评论内容',
    images TEXT COMMENT '评论图片JSON',
    merchant_reply TEXT COMMENT '商家回复',
    reply_time TIMESTAMP NULL COMMENT '回复时间',
    is_anonymous TINYINT DEFAULT 0 COMMENT '是否匿名: 1-是, 0-否',
    status TINYINT DEFAULT 1 COMMENT '状态: 1-显示, 0-隐藏',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP COMMENT '创建时间',
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT '更新时间',
    FOREIGN KEY (order_id) REFERENCES orders(id),
    FOREIGN KEY (order_item_id) REFERENCES order_items(id),
    FOREIGN KEY (product_id) REFERENCES products(id),
    FOREIGN KEY (user_id) REFERENCES users(id),
    INDEX idx_product_id (product_id),
    INDEX idx_user_id (user_id),
    INDEX idx_rating (rating),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='评论表';

-- 收藏表
CREATE TABLE IF NOT EXISTS favorites (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '用户ID',
    product_id INT NOT NULL COMMENT '商品ID',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (product_id) REFERENCES products(id) ON DELETE CASCADE,
    UNIQUE KEY uk_user_product (user_id, product_id),
    INDEX idx_user_id (user_id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='商品收藏表';

-- 积分记录表
CREATE TABLE IF NOT EXISTS points_logs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    user_id INT NOT NULL COMMENT '用户ID',
    type TINYINT NOT NULL COMMENT '类型: 1-获取, 2-消费, 3-过期',
    points INT NOT NULL COMMENT '变动积分',
    before_points INT NOT NULL COMMENT '变动前积分',
    after_points INT NOT NULL COMMENT '变动后积分',
    order_id INT COMMENT '关联订单ID',
    reason VARCHAR(255) COMMENT '变动原因',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (user_id) REFERENCES users(id) ON DELETE CASCADE,
    FOREIGN KEY (order_id) REFERENCES orders(id) ON DELETE SET NULL,
    INDEX idx_user_id (user_id),
    INDEX idx_type (type),
    INDEX idx_created_at (created_at)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='积分记录表';

-- 系统配置表
CREATE TABLE IF NOT EXISTS system_configs (
    id INT PRIMARY KEY AUTO_INCREMENT,
    config_key VARCHAR(100) NOT NULL UNIQUE COMMENT '配置键',
    config_value TEXT COMMENT '配置值',
    description VARCHAR(255) COMMENT '配置描述',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_config_key (config_key)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COMMENT='系统配置表';

-- 初始化数据
-- 插入角色
INSERT INTO roles (name, code, description) VALUES
('超级管理员', 'admin', '系统最高权限管理员'),
('商户/摊主', 'merchant', '经营商品的商户或摊主'),
('配送员', 'delivery', '负责订单配送的人员'),
('普通用户', 'customer', '注册购买商品的用户');

-- 插入权限
INSERT INTO permissions (name, code, resource, action, description) VALUES
('查看用户', 'user:view', 'user', 'view', '查看用户信息'),
('创建用户', 'user:create', 'user', 'create', '创建用户'),
('编辑用户', 'user:edit', 'user', 'edit', '编辑用户信息'),
('删除用户', 'user:delete', 'user', 'delete', '删除用户'),
('查看商品', 'product:view', 'product', 'view', '查看商品信息'),
('创建商品', 'product:create', 'product', 'create', '创建商品'),
('编辑商品', 'product:edit', 'product', 'edit', '编辑商品信息'),
('删除商品', 'product:delete', 'product', 'delete', '删除商品'),
('查看订单', 'order:view', 'order', 'view', '查看订单信息'),
('创建订单', 'order:create', 'order', 'create', '创建订单'),
('编辑订单', 'order:edit', 'order', 'edit', '编辑订单状态'),
('取消订单', 'order:cancel', 'order', 'cancel', '取消订单'),
('查看库存', 'inventory:view', 'inventory', 'view', '查看库存信息'),
('入库操作', 'inventory:in', 'inventory', 'in', '商品入库操作'),
('出库操作', 'inventory:out', 'inventory', 'out', '商品出库操作'),
('查看配送', 'delivery:view', 'delivery', 'view', '查看配送信息'),
('接单配送', 'delivery:accept', 'delivery', 'accept', '接收配送任务'),
('更新配送状态', 'delivery:update', 'delivery', 'update', '更新配送状态'),
('查看统计', 'statistics:view', 'statistics', 'view', '查看统计数据'),
('系统配置', 'system:config', 'system', 'config', '系统配置管理');

-- 分配角色权限
-- 超级管理员拥有所有权限
INSERT INTO role_permissions (role_id, permission_id)
SELECT 1, id FROM permissions;

-- 商户权限
INSERT INTO role_permissions (role_id, permission_id) VALUES
(2, 5), (2, 6), (2, 7), (2, 8),
(2, 9), (2, 11),
(2, 13), (2, 14), (2, 15),
(2, 19);

-- 配送员权限
INSERT INTO role_permissions (role_id, permission_id) VALUES
(3, 9), (3, 16), (3, 17), (3, 18);

-- 普通用户权限
INSERT INTO role_permissions (role_id, permission_id) VALUES
(4, 5), (4, 10);

-- 插入商品分类
INSERT INTO categories (name, code, parent_id, sort_order) VALUES
('水果', 'fruit', 0, 1),
('蔬菜', 'vegetable', 0, 2),
('海鲜', 'seafood', 0, 3),
('肉类', 'meat', 0, 4),
('冷冻食品', 'frozen', 0, 5),
('乳制品', 'dairy', 0, 6);

-- 插入默认管理员用户 (密码: 123456)
INSERT INTO users (username, password, phone, email, nickname, role_id, status, level) VALUES
('admin', '$2b$12$yUwJXJgp0M8u9lPYg50vLu7lZ4snW8Eqdh87erCgN7rEyiFzLkdE.', '13800138000', 'admin@example.com', '超级管理员', 1, 1, 4),
('merchant1', '$2b$12$yUwJXJgp0M8u9lPYg50vLu7lZ4snW8Eqdh87erCgN7rEyiFzLkdE.', '13800138001', 'merchant1@example.com', '新鲜果蔬店', 2, 1, 1),
('merchant2', '$2b$12$yUwJXJgp0M8u9lPYg50vLu7lZ4snW8Eqdh87erCgN7rEyiFzLkdE.', '13800138002', 'merchant2@example.com', '海鲜水产铺', 2, 1, 1),
('delivery1', '$2b$12$yUwJXJgp0M8u9lPYg50vLu7lZ4snW8Eqdh87erCgN7rEyiFzLkdE.', '13800138003', 'delivery1@example.com', '配送员小王', 3, 1, 1),
('user1', '$2b$12$yUwJXJgp0M8u9lPYg50vLu7lZ4snW8Eqdh87erCgN7rEyiFzLkdE.', '13800138004', 'user1@example.com', '普通用户', 4, 1, 2);

-- 插入示例商品
INSERT INTO products (name, category_id, merchant_id, image, original_price, discount_price, stock, weight, unit, shelf_life, origin, description, is_recommended, status) VALUES
('红富士苹果', 1, 2, '/images/apple.jpg', 8.99, 6.99, 500, 1.00, '斤', 30, '山东烟台', '新鲜红富士苹果，脆甜多汁', 1, 1),
('香蕉', 1, 2, '/images/banana.jpg', 5.99, 4.99, 300, 1.00, '斤', 15, '海南', '进口香蕉，软糯香甜', 1, 1),
('西红柿', 2, 2, '/images/tomato.jpg', 4.99, 3.99, 400, 1.00, '斤', 10, '本地', '新鲜西红柿，自然成熟', 0, 1),
('黄瓜', 2, 2, '/images/cucumber.jpg', 3.99, 2.99, 600, 1.00, '斤', 7, '本地', '新鲜黄瓜，清脆爽口', 0, 1),
('基围虾', 3, 3, '/images/shrimp.jpg', 49.99, 39.99, 200, 1.00, '斤', 3, '广东湛江', '鲜活基围虾，肉质鲜嫩', 1, 1),
('大闸蟹', 3, 3, '/images/crab.jpg', 89.99, 69.99, 100, 1.00, '斤', 7, '江苏阳澄湖', '阳澄湖大闸蟹，膏满黄肥', 1, 1),
('猪肉', 4, 2, '/images/pork.jpg', 29.99, 24.99, 300, 1.00, '斤', 5, '本地', '新鲜猪肉，精选五花肉', 0, 1),
('牛肉', 4, 2, '/images/beef.jpg', 59.99, 49.99, 150, 1.00, '斤', 7, '内蒙古', '内蒙古牛肉，肉质鲜美', 1, 1),
('速冻饺子', 5, 2, '/images/dumpling.jpg', 25.99, 19.99, 400, 1.00, '袋', 180, '本地', '速冻水饺，多种口味', 0, 1),
('纯牛奶', 6, 2, '/images/milk.jpg', 59.99, 49.99, 500, 1.00, '箱', 30, '内蒙古', '纯牛奶，营养健康', 1, 1);

-- 插入优惠券
INSERT INTO coupons (name, code, type, value, min_amount, total_count, start_time, end_time, user_level, description) VALUES
('新人专享券', 'NEW10', 1, 10.00, 50.00, 1000, NOW(), DATE_ADD(NOW(), INTERVAL 30 DAY), 1, '新用户专享满50减10元'),
('满100减20', 'SAVE20', 1, 20.00, 100.00, 500, NOW(), DATE_ADD(NOW(), INTERVAL 15 DAY), 1, '满100元减20元'),
('8折优惠券', 'DISCOUNT20', 2, 0.80, 0.00, 300, NOW(), DATE_ADD(NOW(), INTERVAL 7 DAY), 2, '全场8折优惠'),
('无门槛5元', 'FREE5', 3, 5.00, 0.00, 2000, NOW(), DATE_ADD(NOW(), INTERVAL 10 DAY), 1, '无门槛立减5元');

-- 插入系统配置
INSERT INTO system_configs (config_key, config_value, description) VALUES
('delivery_fee', '5.00', '基础配送费'),
('free_delivery_amount', '50.00', '免配送费门槛'),
('points_per_yuan', '1', '每消费1元获得积分'),
('points_value', '100', '100积分抵扣1元'),
('warning_stock', '10', '库存预警阈值'),
('expiry_warning_days', '7', '临期商品提醒天数');

-- 恢复外键检查
SET FOREIGN_KEY_CHECKS = 1;
