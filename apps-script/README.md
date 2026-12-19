# Google Drive 上傳服務（Apps Script）部署步驟

目的：讓學生在 Digipad 頁面上傳的圖片／檔案，存進老師的 Google Drive，
不用升級 Firebase Blaze，也不用啟用 Firebase Storage。

原理：Apps Script Web App 以老師帳號執行，收到檔案後存入 Drive 資料夾
「Digipad 上傳／{boardId}」，並把檔案設為「知道連結的人可檢視」，
回傳檔案 ID；Digipad 貼文只存這個 ID，顯示時用 Drive 的縮圖／預覽連結。

## 部署（只需做一次）
1. 用老師的 Google 帳號開啟 https://script.google.com ，新增專案，命名為「Digipad 上傳」
2. 把 `Code.gs` 的內容整份貼上（取代預設程式碼）
3. 在編輯器先手動執行一次 `setup` 函式，完成 Google Drive 授權（會跳出授權畫面）
4. 右上「部署」→「新增部署」→ 類型選「網頁應用程式」
   - 執行身分：我（老師本人）
   - 存取權：任何人
5. 複製產生的 Web App 網址（結尾是 `/exec`）
6. 把網址填入 `public/drive-config.js` 的 `DRIVE_UPLOAD_URL`
7. 重新部署 Hosting：`firebase deploy --only hosting`

## 注意
- 學生上傳等於把檔案寫進老師的 Drive，請留意學校帳號的 Drive 容量
- 單檔建議 15 MB 以內（頁面有檢查）；Apps Script 本身也有約 50 MB 的請求上限
- 之後若修改 Code.gs，要用「部署 → 管理部署 → 編輯 → 新版本」重新部署，網址才不會變
- 不想再讓人上傳時，到 Apps Script 把該部署封存，或把存取權改掉即可

## 競賽成績自動寄信（2026-12-20 新增）
競賽結束時，前端把成績 CSV 送到同一個 Apps Script，由 `MailApp` 寄給
**執行帳號本人**（牆主 email），附件為 CSV。收件人忽略前端傳入值、只寄給自己，
避免公開 Web App 變成寄信跳板；同一場次（reportId）6 小時內不重複寄，
每日上限 30 封。

更新既有部署：
1. 把新版 `Code.gs` 整份貼回 Apps Script 專案
2. 在編輯器手動執行一次 `setup`，同意新增的寄信授權（會顯示剩餘額度）
3. 「部署 → 管理部署 → 編輯 → 版本選『新版本』→ 部署」，網址不變，
   `public/drive-config.js` 不用改
4. 回 Teacher Wall 開一場競賽實測，結束後確認信箱收到成績 CSV

注意：其他老師用自己的 Apps Script 部署時，成績會寄到他們自己的信箱，天然隔離。
