# 调试记录: frontend-login-error

**状态:** [OPEN]  
**创建时间:** 2026-05-30  
**问题描述:** 输入账号密码不能登录，前端控制台报错

---

## 假设列表 (Hypotheses)

| ID | 假设描述 | 验证方式 | 状态 |
|----|----------|----------|------|
| H1 | 前端请求路径与后端不匹配（baseURL 或 API 路径问题） | 检查请求 URL 和后端路由 | 待验证 |
| **H2** | **前端请求字段名与后端期望不一致（发送 username，期望 account）** | 对比请求体字段和后端接口定义 | **✅ 已确认** |
| **H3** | **响应 token 字段不匹配（前端期望 token，后端返回 access_token）** | 检查拦截器判断和实际返回字段 | **✅ 已确认** |
| H4 | 数据库中用户密码哈希仍然无效或验证失败 | 检查数据库值和后端 bcrypt 验证 | 待验证 |
| H5 | CORS 跨域配置问题导致请求被浏览器拦截 | 检查浏览器控制台 CORS 错误 | 待验证 |
| **H6** | **用户角色字段不匹配（前端期望 roles，后端返回 role）** | 检查 user store 处理逻辑 | **✅ 已确认** |

---

## 插桩记录 (Instrumentation)

| 时间 | 位置 | 内容 |
|------|------|------|
| 2026-05-30 | frontend/src/stores/user.js:37-112 | 添加登录请求和响应的日志上报，验证 H2（字段不匹配）和 H3（token 字段不匹配） |
| 2026-05-30 | backend/routes/auth.py:28-156 | 添加后端登录接口接收到的字段和返回字段的日志上报 |

---

## 日志分析 (Log Analysis)

| 时间 | 来源 | 内容 | 相关假设 |
|------|------|------|----------|
| 2026-05-30 | backend | 接收到字段: `account`, 返回 token 字段: `access_token` | H2, H3 ✅ 已确认 |

---

## 修复记录 (Fixes)

| 时间 | 位置 | 问题 | 修复方案 | 状态 |
|------|------|------|----------|------|
| 2026-05-30 | user.js:login | 请求字段不匹配 | 前端发送 `username` → `account` | ✅ 已修复 |
| 2026-05-30 | user.js:login | Token 字段不匹配 | 前端读取 `token` → `access_token` | ✅ 已修复 |
| 2026-05-30 | user.js:login | 角色字段不匹配 | 前端读取 `user.roles` → `user.role.code` | ✅ 已修复 |
| 2026-05-30 | user.js:login | 权限字段不匹配 | 前端读取 `user.permissions` → `user.role.permissions[].code` | ✅ 已修复 |
| 2026-05-30 | user.js:getUserInfo | 字段不匹配 | 同上修复 | ✅ 已修复 |
| 2026-05-30 | Register.vue | 不存在的 logo.png | 改用 Element Plus ShoppingBag 图标 | ✅ 已修复 |
| 2026-05-30 | Register.vue | 确认密码字段不匹配 | 前端发送 `confirmPassword` → `confirm_password` | ✅ 已修复 |
| 2026-05-30 | Register.vue | 验证码字段 | 移除未使用的验证码字段 | ✅ 已修复 |

---

## 验证结果 (Verification)

| 阶段 | 结果 | 时间 |
|------|------|------|
| pre-fix | - | - |
| post-fix | - | - |
