# YRES Teacher Wall（簡易 Digipad）

陪老師上課的一面牆：簡報、共作、競賽、互動、手機示範都在這裡。老師用 Google 帳號登入建立一面牆，把連結給學生，學生**掃碼免登入**就能貼文字、圖片、連結、YouTube 影片、音訊和檔案，還可以按讚、留言。老師（牆主）可以完整管理自己的牆，並把整面牆切換成全螢幕簡報直接上課。安裝出來的預設就是溫暖版：首頁文案、示範牆與按鈕提示都淺白親切，讓老師和學生容易接收。

- 後端：Firebase Hosting + Firestore + Authentication（免費 Spark 方案即可，不用信用卡）
- 檔案上傳：串接 Google Drive（透過 Apps Script，**不用**升級 Firebase Blaze）
- 發文體驗比照 Padlet：按「＋ 張貼」打開視窗，**直接 Ctrl+V 貼上**圖片或連結就能貼，或把檔案拖進去，幾乎不用打字

## 功能

- **首頁與我的牆面**：登入後首頁列出你建立／認領的牆，一鍵開啟、改名、刪除、建立新牆
- **Google 登入與牆主制**：新牆自動綁定牆主；舊牆可按「認領這面牆」接管。只有牆主能刪貼文／刪牆／改設定，學生仍免登入貼文、按讚、留言
- **留言登入開關**：每面牆可設定「留言需登入 Google」，留言會顯示帳號名稱與裝置標示（如 iPad · Safari）
- **五種版面**：牆面 Wall、欄位 Shelf（分區欄位）、網格 Grid、串流 Stream、自由形式 Freeform（可拖放）
- **完整編輯**：牆名、說明、區段名稱都可點按修改；區段可左右移動；Shelf 卡片可拖曳排序、換區段；每張卡片可原地編輯
- **貼文**：標題、內文、連結、圖片、YouTube 內嵌、音訊、Drive 檔案（圖片顯示、PDF／影片內嵌預覽）
- **互動卡**：貼文時可選四種互動型別，學生免登入參與、結果即時同步
  - **投票**：點選即時長條圖＋百分比，可改投
  - **Q&A**：匿名提問、按讚排序，牆主可標記已回答
  - **文字雲**：輸入詞語，字級依頻率放大、顏色輪替
  - **測驗**：牆主設定正確答案，學生填暱稱作答、即時對錯＋排行榜（答對 +100 分）
- **簡報模式**：全螢幕播放整面牆，媒體滿版＋底部說明色塊（點圖片可隱藏說明）、自動播放、縮圖列、每張投影片專屬 QR 碼、匯出 PDF、聚光燈同步（牆主主持，學生畫面跟隨）；互動卡採混搭版式——投票／文字雲同頁左側結果、右側 QR 掃描參與，測驗／Q&A 兩頁（題目＋大 QR → 下一張顯示結果）
- **📱 即時示範**：桌面簡報時把另一個視窗／分頁（iPad 畫面用傳輸線接電腦、QuickTime 開成視窗；或學習平台、Meet 分頁）浮在投影片旁，可拖曳縮放，翻頁不中斷，關閉簡報自動停止擷取
- **🏆 競賽模式**：同一區段的測驗卡組成一場競賽，學生掃 QR 或輸入 6 位 PIN 加入，限時作答、速度計分（答對 500–1000 分）、即時排行榜、頒獎台；結束可匯出成績 CSV，並可自動寄 CSV 到牆主 email（需 Apps Script 寄信授權，見步驟 4）
- **卡片預覽**：在牆面上點任一卡片，彈出它在簡報模式的樣子
- **手機友善**：底部導覽列、觸控目標加大；學生在已認領的牆上只看到精簡畫面；簡報手機直屏時媒體完整在上、說明獨立在下，不遮擋畫面
- 搜尋、排序、牆面背景色、文字大小、分享連結一鍵複製；在牆面空白處點兩下也能新增貼文
- **AI 也能張貼**：附 AI 技能包，AI 助理可直接建牆、發文、編修牆面（見下方）

## 安裝（約 20–30 分鐘）

> **懶人法：讓 AI 幫你裝。** 把 [`install-skill/`](install-skill/SKILL.md) 技能包交給你的 AI 助理（或下載首頁的「安裝技能包」zip），它會一步步引導你建立 Firebase 專案、填設定、部署並驗證；你只需要親自登入 Google 帳號和按授權。手動安裝則照下面步驟。

### 需求

- 一個 Google 帳號（建議用學校或專用帳號，牆面資料與上傳檔案都存在這個帳號下）
- 電腦上安裝 [Node.js](https://nodejs.org/)（為了用 Firebase CLI），或使用 Google Cloud Shell（免安裝，瀏覽器即可）

> ⚠️ **學校帳號注意**：學校 Google Workspace 帳號常被網域管理員的政策擋下，無法建立 Firebase / Google Cloud 專案（錯誤訊息會提到缺少 `resourcemanager.projects.create` 權限、父項資源只有停用的「無組織」），這不是操作錯誤，重試也沒用。兩個解法：
> 1. **改用個人 Gmail 帳號安裝**（最快）：免費 Spark 方案不用信用卡，功能完全相同。研習教學時建議學員先備一個個人 Gmail。
> 2. **請學校網域管理員開權限**：授予該帳號「專案建立者（Project Creator）」角色後再建立。

### 步驟 1：建立 Firebase 專案

1. 到 [Firebase Console](https://console.firebase.google.com/) → 新增專案（免費 Spark 方案即可，Google Analytics 可不開）
2. 左側選單 **建構 → Firestore Database** → 建立資料庫（Standard 版、選離你近的區域如 `asia-east1`；模式選正式環境即可，下一步部署會換上本專案的規則）
3. 左側選單 **建構 → Authentication** → 開始使用 → 登入方式 → 啟用 **Google** 供應商（支援電子郵件選你自己）

### 步驟 2：註冊 Web App 並填設定

1. 專案設定（齒輪）→ 一般 → 你的應用程式 → 選 Web（`</>`）→ 註冊應用程式，取得 `firebaseConfig`
2. 把本專案下載或 clone 下來
3. 編輯 `public/firebase-config.js`，把 `firebaseConfig` 的值貼上（格式已備好，換掉 `YOUR_...` 即可）
4. 編輯 `.firebaserc`，把 `YOUR_PROJECT_ID` 換成你的專案 ID

### 步驟 3：部署

```bash
npm install -g firebase-tools
firebase login
firebase deploy --only hosting,firestore
```

部署完成會得到你的網址：`https://<你的專案ID>.web.app`

> 注意：不要部署 `storage`，本專案不需要 Firebase Storage（啟用它需要升級 Blaze 付費方案）。上面的指令已限定只部署 hosting 與 firestore。

### 步驟 4（選用，但建議）：開啟 Google Drive 上傳＋競賽成績自動寄信

不做這一步也能用，只是學生不能直接上傳檔案（仍可貼圖片／檔案連結），競賽結束也不會自動寄成績（仍可手動匯出 CSV）。同一個 Apps Script 同時負責上傳與寄信，授權時請一併同意「傳送電子郵件」。

1. 依 [apps-script/README.md](apps-script/README.md) 的步驟，把 `apps-script/Code.gs` 部署成 Apps Script Web App（執行身分選你自己、存取權選「任何人」）
2. 把得到的 `/exec` 網址填進 `public/drive-config.js`
3. 重新部署：`firebase deploy --only hosting`

上傳的檔案會存進你 Drive 的「Digipad 上傳」資料夾（每面牆一個子資料夾），並自動設成「知道連結的人可檢視」。單檔上限 15 MB，容量算在你的 Drive 額度。競賽結束時成績 CSV 會自動寄到你自己的信箱（只寄執行帳號本人、每日上限 30 封、建場時可關閉、失敗可重寄）。

## 使用方式

- 打開你的網址 → 按「以 Google 登入」→ 首頁按「＋ 建立新牆」→ 把新牆的網址複製給學生
- 學生打開連結 → 按黃色「＋ 張貼」→ 貼上圖片／連結，或打字 → 按「發布」（免登入）
- 牆主在卡片右上角 ✎ 編輯、⋮ 刪除；點牆名改名；「⋯ 更多」裡有外觀設定與留言登入開關
- 按「▶ 簡報」全螢幕播放；簡報中可開聚光燈讓學生畫面跟隨、掃 QR 碼直達某張投影片、匯出 PDF，或按「📱 即時示範」把 iPad／分頁畫面嵌在投影片旁
- 競賽：先在同一區段建好測驗卡 → 牆面按「🏆 競賽」→ 學生掃 QR 或輸入 PIN 加入 → 主持公布答案與排行榜 → 結束匯出／自動寄成績 CSV
- 注意：在 LINE 等 App 內建瀏覽器裡 Google 登入會被擋，請用 Safari／Chrome 開啟（網站會自動提示）

## 安全性說明（重要）

本專案是為**課堂情境**設計，取捨是「學生免登入、貼上就發布」：

- 任何人可免登入貼文、按讚，也可建立尚無牆主的新牆；**已認領的牆只有牆主能刪貼文、改設定**
- 不要在牆上放機密或個資；牆面連結只分享給你的班級
- 留言可開啟「需登入 Google」開關，避免匿名留言
- 若需要更嚴格的控管（例如只有老師能建牆），請自行調整 `firestore.rules`

## 專案結構

```
public/
  index.html          主程式（單頁應用）
  firebase-config.js  你的 Firebase 設定（需自填）
  drive-config.js     Drive 上傳服務網址（選填）
  ai-posting-skill.zip          AI 張貼技能包（首頁下載用）
  wall-content-editor-skill.zip AI 編修技能包（首頁下載用）
apps-script/
  Code.gs             Drive 上傳服務（Apps Script）
  README.md           Apps Script 部署步驟
firebase.json         Firebase 部署設定
firestore.rules       Firestore 安全規則（牆主制課堂版）
ai-posting-skill/     AI 張貼技能包原始碼（讓 AI 直接建牆、發文、編輯）
install-skill/        AI 安裝技能包（讓 AI 引導你把本站裝到自己的帳號）
```

## AI 張貼技能包

`ai-posting-skill/` 是一份給 AI 助理用的技能包：設定好你自己的 Firebase 專案 ID 後，AI 就能透過 Firestore REST 直接幫你建牆、發文（文字／連結／YouTube／圖片／音訊）、建立互動卡與競賽測驗題、編輯卡片與區段。用法見 [ai-posting-skill/SKILL.md](ai-posting-skill/SKILL.md)。AI 建的牆初始為未認領狀態，記得打開按「認領這面牆」接管管理。

## 開發

本專案使用 **Muse AI** 協助開發（Developed with the help of Muse AI）。

## 授權

MIT License，歡迎自由使用、修改與分享，詳見 [LICENSE](LICENSE)。
