# 環境變數配置說明

本專案使用 `.env` 檔案來管理環境變數配置。

## 設定檔位置
```
backend/.env
```

## 配置項目說明

### Flask 伺服器設定
- `FLASK_RUN_PORT`: Flask 應用程式端口 (預設: 5000)
- `FLASK_RUN_HOST`: Flask 應用程式主機位址 (預設: 127.0.0.1)
- `FLASK_DEBUG`: 是否啟用除錯模式 (True/False，預設: False)

### 管理員帳號設定
- `ADMIN_ACCOUNT`: 管理員帳號 (預設: admin)
- `ADMIN_PASSWORD`: 管理員密碼 (預設: password)

### JWT 認證設定
- `JWT_SECRET_KEY`: JWT 令牌加密金鑰 (建議使用強密鑰)
- `JWT_ALGORITHM`: JWT 加密演算法 (預設: HS256)

## 範例設定檔

```env
# Flask 伺服器設定
FLASK_RUN_PORT=8080
FLASK_RUN_HOST=0.0.0.0
FLASK_DEBUG=True

# 登入帳密設定
ADMIN_ACCOUNT=admin
ADMIN_PASSWORD=your_secure_password

# JWT 設定
JWT_SECRET_KEY=your-super-secret-jwt-key
JWT_ALGORITHM=HS256
```

## 使用方式

1. 複製 `.env.example` 為 `.env` (如果有範例檔案)
2. 根據需求修改配置值
3. 重新啟動 Flask 應用程式

```bash
python app.py
```

## 安全注意事項

- **請勿將 `.env` 檔案提交到版本控制系統**
- 在 `.gitignore` 中加入 `.env` 以避免意外提交
- 生產環境請使用強密碼和金鑰
- 定期更新 JWT 金鑰

## 常見問題

### Q: 修改端口後無法連接？
A: 確認防火牆設定是否允許新端口，以及前端設定是否指向正確的端口。

### Q: Debug 模式無法關閉？
A: 檢查 `FLASK_DEBUG` 設定值，必須是 `False` 才會關閉除錯模式。

### Q: JWT 認證失效？
A: 檢查 `JWT_SECRET_KEY` 是否正確，修改金鑰後現有令牌會失效。