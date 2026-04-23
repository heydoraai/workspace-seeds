# SnapDeploy API 使用指南

## 认证

所有 API 请求需要在 Header 中携带 API Key：

```
Authorization: Bearer sd_your_api_key_here
```

API Key 在 Dashboard → Settings → API Keys 页面生成。每个 Key 可设置权限范围（只读 / 读写 / 管理员）。

## 项目管理

### 创建项目

```
POST /api/v1/projects
```

请求体：

```json
{
  "name": "my-blog",
  "repo_url": "https://github.com/user/my-blog",
  "branch": "main",
  "runtime": "nodejs18",
  "build_command": "npm run build",
  "start_command": "npm start",
  "env_vars": {
    "DATABASE_URL": "postgres://...",
    "NODE_ENV": "production"
  }
}
```

| 参数 | 必填 | 说明 |
|------|------|------|
| name | 是 | 项目名称，全局唯一，只允许小写字母、数字和短横线 |
| repo_url | 是 | GitHub 仓库地址，需要提前授权 |
| branch | 否 | 部署分支，默认 main |
| runtime | 是 | 运行时环境：nodejs18 / python311 / go121 |
| build_command | 否 | 构建命令，留空则跳过构建步骤 |
| start_command | 是 | 启动命令 |
| env_vars | 否 | 环境变量键值对 |

### 列出项目

```
GET /api/v1/projects?page=1&per_page=20
```

返回示例：

```json
{
  "data": [
    {
      "id": "proj_abc123",
      "name": "my-blog",
      "status": "running",
      "url": "https://my-blog.snapdeploy.app",
      "last_deployed_at": "2026-04-18T10:30:00Z"
    }
  ],
  "total": 1,
  "page": 1
}
```

### 触发部署

```
POST /api/v1/projects/:id/deploy
```

可选参数：

```json
{
  "branch": "feature/new-ui",
  "commit_sha": "abc1234"
}
```

不传参数则使用默认分支的最新 commit。

## 日志

### 获取实时日志

```
GET /api/v1/projects/:id/logs?follow=true&tail=100
```

使用 Server-Sent Events (SSE) 推送实时日志。`tail` 参数指定返回最近的日志行数。

## 错误码

| 状态码 | 含义 |
|--------|------|
| 401 | API Key 无效或过期 |
| 403 | 权限不足（Key 的权限范围不够） |
| 404 | 项目不存在 |
| 409 | 部署冲突（上一次部署还在进行中） |
| 422 | 请求参数校验失败 |
| 429 | 请求频率超限（免费版：60次/分钟） |
