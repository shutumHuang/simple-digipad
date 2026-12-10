# 簡易 Digipad（Simple Digipad）

一個 Padlet 風格的課堂共作牆：老師建立一面牆，把連結給學生，學生**免登入**就能貼文字、圖片、連結、YouTube 影片、音訊和檔案，還可以按讚、留言。

- 後端：Firebase Hosting + Firestore（免費 Spark 方案即可，不用信用卡）
- 檔案上傳：串接 Google Drive（透過 Apps Script，**不用**升級 Firebase Blaze）
- 發文體驗比照 Padlet：按「＋ 張貼」打開視窗，**直接 Ctrl+V 貼上**圖片或連結就能貼，或把檔案拖進去，幾乎不用打字

## 功能

- 五種版面：牆面 Wall（磚牆）、欄位 Shelf（分區欄位）、網格 Grid、串流 Stream、自由形式 Freeform（可拖放）
- 區段（Shelf）：可新增區段，每個區段有自己的「＋」新增列
- 貼文：標題、內文、連結、圖片、YouTube 內嵌、音訊、Drive 檔案（圖片顯示、PDF／影片內嵌預覽、其他檔案下載連結）
- 便利貼顏色、按讚、留言、搜尋、排序、牆面背景色
- 分享按鈕一鍵複製牆面連結；在牆面空白處點兩下也能新增貼文

## 安裝（約 15 分鐘）

### 需求

- 一個 Google 帳號
- 電腦上安裝 [Node.js](https://nodejs.org/)（為了用 Firebase CLI），或使用 Google Cloud Shell（免安裝）

### 步驟 1：建立 Firebase 專案

1. 到 [Firebase Console](https://console.firebase.google.com/) → 新增專案（免費 Spark 方案即可，Google Analytics 可不開）
2. 左側選單 **建構 → Firestore Database** → 建立資料庫（Standard 版，正式環境模式先沒關係，下一步會換規則）
3. 專案設定（齒輪）→ 一般 → 你的應用程式 → 選 Web（`</>`）→ 註冊應用程式，取得 `firebaseConfig`

### 步驟 2：填設定

1. 把本專案下載或 clone 下來
2. 編輯 `public/firebase-config.js`，把 `firebaseConfig` 的值貼上（格式已備好，換掉 `YOUR_...` 即可）
3. 編輯 `.firebaserc`，把 `YOUR_PROJECT_ID` 換成你的專案 ID

### 步驟 3：部署

```bash
npm install -g firebase-tools
firebase login
firebase deploy --only hosting,firestore
```

部署完成會得到你的網址：`https://<你的專案ID>.web.app`

> 注意：不要部署 `storage`（本專案不需要 Firebase Storage）。`firebase.json` 已設定好只部署 hosting 與 firestore 時的行為；若執行完整 `firebase deploy` 也沒關係，Storage 未啟用時該部分會被略過或報錯，不影響 hosting。

### 步驟 4（選用）：開啟 Google Drive 上傳

不做這一步也能用，只是學生不能直接上傳檔案（仍可貼圖片／檔案連結）。

1. 依 [apps-script/README.md](apps-script/README.md) 的步驟，把 `apps-script/Code.gs` 部署成 Apps Script Web App（執行身分選你自己、存取權選「任何人」）
2. 把得到的 `/exec` 網址填進 `public/drive-config.js`
3. 重新部署：`firebase deploy --only hosting`

上傳的檔案會存進你 Drive 的「Digipad 上傳」資料夾（每面牆一個子資料夾），並自動設成「知道連結的人可檢視」。單檔建議 15 MB 以內，容量算在你的 Drive 額度。

## 使用方式

- 打開你的網址 → 按右上角「＋ 建立新牆」→ 把新牆的網址複製給學生
- 學生打開連結 → 按右下角黃色「＋ 張貼」→ 貼上圖片／連結，或打字 → 按「發布」
- 在貼文卡片的「⋮」可以刪除該貼文；按 ❤ 按讚、💬 留言

## 安全性說明（重要）

本專案是為**課堂情境**設計：`firestore.rules` 允許任何人讀寫牆面與貼文（學生免登入的前提）。請注意：

- 不要在牆上放機密或個資
- 知道牆面網址的人就能貼文與刪除貼文；牆面 ID 是隨機字串，請只分享給你的班級
- 若需要登入控管，請自行改用 Firebase Authentication 並調整規則

## 專案結構

```
public/
  index.html          主程式（單頁應用）
  firebase-config.js  你的 Firebase 設定（需自填）
  drive-config.js     Drive 上傳服務網址（選填）
apps-script/
  Code.gs             Drive 上傳服務（Apps Script）
  README.md           Apps Script 部署步驟
firebase.json         Firebase 部署設定
firestore.rules       Firestore 安全規則（課堂開放版）
ai-posting-skill/     AI 張貼技能包（讓 AI 直接建牆、發文、編輯）
```

## AI 張貼技能包

`ai-posting-skill/` 是一份給 AI 助理用的技能包：設定好你自己的 Firebase 專案 ID 後，AI 就能透過 Firestore REST 直接幫你建牆、發文（文字／連結／YouTube／圖片／音訊）、編輯卡片與區段。用法見 [ai-posting-skill/SKILL.md](ai-posting-skill/SKILL.md)。

## 開發

本專案使用 **Muse AI** 協助開發（Developed with the help of Muse AI）。

## 授權

MIT License，歡迎自由使用、修改與分享，詳見 [LICENSE](LICENSE)。
