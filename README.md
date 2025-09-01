# 飲食追蹤系統

基於 work-tracker 架構建立的簡化版飲食記錄系統。

## 功能特色
- 食物類別管理（主食類、蛋白質類、蔬菜類等）
- 食物資料庫管理
- 飲食紀錄（支援早餐、午餐、晚餐、點心）
- 簡單統計分析
- JWT 權限控制

## 技術棧
- 後端: Flask + SQLAlchemy + SQLite
- 前端: Vue.js 3 + Element Plus + Axios
- 資料庫: SQLite

## 專案結構
```
food-tracker/
├── backend/          # Flask API 後端
│   ├── app.py       # 主程式
│   ├── models.py    # 資料模型
│   ├── requirements.txt
│   └── .env         # 環境變數
├── frontend/         # Vue.js 前端
│   ├── src/
│   │   ├── views/   # 頁面組件
│   │   ├── components/
│   │   ├── router/
│   │   ├── api.js   # API 介面
│   │   ├── App.vue
│   │   └── main.js
│   ├── public/
│   └── package.json
├── setup.bat        # 初始化腳本
├── start.bat        # 啟動腳本
└── README.md
```

## 快速開始

### 方法一：使用批次檔
1. 執行 `setup.bat` 進行環境設定
2. 執行 `start.bat` 啟動系統
3. 訪問 http://localhost:5000

### 方法二：手動啟動

#### 後端啟動
```bash
cd backend
python -m venv venv
venv\Scripts\activate.bat  # Windows
pip install -r requirements.txt
python app.py
```

#### 前端啟動
```bash
cd frontend
npm install
npm run serve
```

## 預設登入資訊
- 帳號：admin
- 密碼：food123

## 系統功能

### 食物類別管理
- 新增/編輯/刪除食物類別
- 啟用/停用類別狀態

### 食物管理
- 新增食物到資料庫
- 按類別分類管理
- 搜尋功能

### 飲食紀錄
- 記錄每餐吃的食物清單
- 支援四種餐次：早餐、午餐、晚餐、點心
- 可記錄用餐時間和備註

### 統計分析
- 用餐次數統計
- 常吃食物排行榜

## 資料庫結構

### FoodCategory（食物類別）
- 類別名稱、啟用狀態

### Food（食物）
- 食物名稱、所屬類別、描述

### MealRecord（飲食紀錄）
- 用餐日期、餐次、時間、備註

### MealItem（飲食項目）
- 關聯飲食紀錄與食物的多對多關係

## 權限控制
- 查詢功能：無需登入
- 異動功能：需要登入權限（新增、修改、刪除）
- JWT Token 認證機制