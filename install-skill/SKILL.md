# YRES Teacher Wall 安裝技能包

協助使用者把 YRES Teacher Wall（Padlet 風格課堂共作牆）安裝到**他自己的** Google 帳號與 Firebase 專案，得到一套完全獨立、免費的網站：老師 Google 登入建牆管理、學生免登入貼文、全螢幕簡報模式、互動卡（投票／Q&A／文字雲／測驗）、簡報即時示範，以及競賽模式（PIN／QR 加入、限時速度計分、排行榜、成績 CSV 匯出與結束自動寄到牆主 email）。

原始碼：https://github.com/shutumHuang/simple-digipad （MIT 授權）


## 溫暖版預設（2026-12-21 起）

老師安裝出來的 Teacher Wall，預設就是溫暖版，不用自己改：

- **首頁文案**：淺白親切，例如「陪老師上課的一面牆」「貼上去，就完成了」「你的牆，你作主」「讓全班一起參與」「成績自己寄回家」。
- **按鈕與提示**：空牆、登入、簡報、競賽等提示都用陪伴式說法（「沒關係」「放心試」「慢慢來」），功能名稱保留清楚，不用術語嚇老師。
- **示範牆**：安裝後先逛示範牆（`?board=demo`）；若示範牆是空的，依下方種子卡建立 4 張溫暖說明卡，讓老師第一眼就知道怎麼開始。
- **用字原則**：淺白、溫暖、親切；先講老師的好處，再講功能；誠實標示限制，不誇大。之後新增功能文案也照這個原則寫。

### 示範牆種子卡（空牆時建立）

1. `01｜歡迎來到你的牆`：這是陪你上課的一面牆。按右下角「＋ 張貼」，貼上文字、圖片或連結，就完成了。
2. `02｜簡報與即時示範`：按「▶ 簡報」全螢幕播放；桌面簡報可按「📱 即時示範」把手機／平板畫面放在投影片旁。Windows 加 iPhone 先用投屏工具把手機畫面變成視窗。
3. `03｜互動與競賽`：投票、Q&A、文字雲、測驗讓全班一起參與；同一區段測驗卡可組成競賽，成績會寄回牆主信箱。
4. `04｜你的牆，你作主`：登入建立的牆歸你管理，學生掃碼免登入參與；不要在牆上放機密或個資。

## 原則

- 全程使用 Firebase **免費 Spark 方案**。**不要**升級 Blaze、不要新增信用卡、不要啟用 Firebase Storage（檔案上傳走 Google Drive）。
- 所有帳號操作（登入、兩步驟驗證、授權）由使用者本人完成；AI 不索取、不經手密碼與驗證碼。
- 使用者的 Firebase 設定值（apiKey 等）只寫進他自己的專案檔案，不要外傳或貼到公開場合。
- 每一步完成後驗證再下一步；部署後實際打開網站確認，不要只看指令成功訊息。

## 需要使用者親自做的事（AI 無法代勞）

1. 登入 Google 帳號（建議學校或專用帳號；資料與上傳檔案都存在這個帳號下）
2. 在 Firebase Console 點選建立專案、啟用服務（步驟見下，AI 在旁逐步引導）
3. 若出現兩步驟驗證，在手機上核准
4. （選用）部署 Apps Script 時按下授權

## 安裝流程

### 步驟 1：建立 Firebase 專案（使用者操作，AI 引導）

> ⚠️ **先確認帳號能不能建專案**：學校 Google Workspace 帳號若管理後台已打開 Muse 設定，應該可以建立／使用；若仍被網域政策擋下，無法建立 Firebase / Google Cloud 專案，錯誤訊息會提到缺少 `resourcemanager.projects.create` 權限、父項資源只有停用的「無組織」。遇到這個錯誤**不要反覆重試**，直接建議使用者二選一：
> 1. **聯繫學校資訊組協助**，或向資訊組申請一組乾淨帳號（全新、沒人用過、無個資，可安全使用）；也可改用個人 Gmail，免費 Spark 方案不用信用卡，功能完全相同。
> 2. **請學校網域管理員開權限**：授予該帳號「專案建立者（Project Creator）」角色後再建立。

1. 開 https://console.firebase.google.com/ → 新增專案（Spark 免費方案，Google Analytics 可不開）
2. 左側 **建構 → Firestore Database** → 建立資料庫：Standard 版、區域選近的（如 `asia-east1`）、正式環境模式
3. 左側 **建構 → Authentication** → 開始使用 → 登入方式 → 啟用 **Google** 供應商（支援電子郵件選使用者自己）
4. 專案設定（齒輪）→ 一般 → 你的應用程式 → Web（`</>`）→ 註冊應用程式，取得 `firebaseConfig`（含 apiKey、authDomain、projectId、storageBucket、messagingSenderId、appId）

請使用者把 `firebaseConfig` 整段貼給你（這是前端公開設定，不是密碼），或記下 projectId。

### 步驟 2：取得原始碼並填設定（AI 執行）

```bash
git clone https://github.com/shutumHuang/simple-digipad.git teacher-wall
cd teacher-wall
```

用附帶腳本寫入設定（把使用者的 firebaseConfig 存成 JSON 檔傳入）：

```bash
python3 scripts/configure.py --config firebase-config.json
```

腳本會：寫入 `public/firebase-config.js`、把 `.firebaserc` 的專案 ID 換成使用者的、檢查沒有殘留 `YOUR_...` 佔位符。沒有 Python 時手動編輯這兩個檔案，格式照檔案內的範本。

### 步驟 3：部署（AI 執行，使用者登入）

有 Node.js 的環境：

```bash
npm install -g firebase-tools
firebase login          # 使用者本人在瀏覽器完成登入
firebase deploy --only hosting,firestore
```

沒有 Node.js 時改用 **Google Cloud Shell**（https://shell.cloud.google.com，瀏覽器免安裝，內建 firebase CLI）：把專案資料夾壓成 zip 上傳到 Cloud Shell，解壓後在該目錄執行同一條 deploy 指令。注意：Cloud Shell 上傳同名 zip 會變成 `_(1).zip`，先刪舊檔再上傳。

**只部署 hosting 與 firestore，不要部署 storage。**

部署成功會顯示 Hosting URL：`https://<projectId>.web.app`

### 步驟 4：驗證（AI 執行）

1. 打開 `https://<projectId>.web.app`，應看到首頁（介紹、功能卡、「以 Google 登入」按鈕）
2. 請使用者登入一次，確認首頁出現「我的牆面」與「＋ 建立新牆」
3. 建一面測試牆、貼一則文字、按「▶ 簡報」確認全螢幕播放正常
4. 用無痕視窗（未登入）開牆面連結，確認學生能免登入貼文
5. 建一張測驗卡，確認牆面出現「🏆 競賽」可建立競賽（PIN／QR 加入）；桌面簡報中確認「📱 即時示範」按鈕存在（需 Mac／Windows 瀏覽器擷取視窗；iPad／iPhone 畫面用傳輸線接電腦、QuickTime 開成視窗後選取）

### 步驟 5（選用，但建議）：Google Drive 上傳＋競賽成績自動寄信

不做也能用，只是不能直接上傳檔案（仍可貼圖片／檔案連結），競賽結束也不會自動寄成績（仍可手動匯出 CSV）。同一個 Apps Script 同時負責 Drive 上傳與寄信，**授權時務必一併同意「傳送電子郵件」權限**，漏掉這一步自動寄成績不會通。

1. 依 repo 內 `apps-script/README.md`，把 `apps-script/Code.gs` 部署成 Apps Script Web App：執行身分選使用者自己、存取權選「任何人」。部署前先在編輯器手動執行一次 `setup`，同意 Drive 與**傳送電子郵件**授權（執行紀錄會顯示執行帳號與剩餘寄信額度；使用者需親自授權）
2. 把得到的 `/exec` 網址填進 `public/drive-config.js` 的 `DRIVE_UPLOAD_URL`
3. 重新部署：`firebase deploy --only hosting`
4. 驗證上傳：貼文時上傳一張圖片，確認顯示正常；檔案會存進使用者 Drive 的「Digipad 上傳」資料夾。單檔上限 15 MB
5. 驗證自動寄成績：開一場競賽到結算（建場時「結束自動寄成績 CSV 到牆主 email」預設開啟，可關閉），確認結算頁顯示已寄送、使用者信箱收到附 CSV 的信；重新整理結算頁不會重複寄。成績只寄給 Apps Script 執行帳號本人（即牆主自己的信箱），每日上限 30 封；寄送失敗可在結算頁重新寄送或手動「⬇ 匯出成績 CSV」
6. 之後更新 `Code.gs` 時：整份貼回專案 → 執行 `setup` 同意新增授權 → 「部署 → 管理部署 → 編輯 → 版本選新版本 → 部署」，`/exec` 網址不變，`drive-config.js` 不用改

## 常見問題

- **無法建立專案（`resourcemanager.projects.create`）**：學校 Workspace 帳號被網域政策擋下，見步驟 1 的注意事項；換個人 Gmail 或請管理員授予 Project Creator 角色，不要反覆重試。
- **登入沒反應／閃回首頁**：多半是在 LINE 等 App 內建瀏覽器，Google 會擋登入。改用 Safari／Chrome 開啟（網站會自動顯示提示）。
- **建立新牆按了沒反應**：強制重新載入（Mac：Cmd+Shift+R）清快取。
- **部署時要求升級 Blaze**：代表誤部署了 storage 或啟用了需付費的服務；回到步驟 3，只部署 `hosting,firestore`。
- **專案配額不足**：Google 帳號的專案數有上限，需先關閉不用的舊專案（注意：關閉不會立即釋放配額）。
- **競賽結束沒收到成績信**：多半是 Apps Script 尚未更新到含寄信的新版 `Code.gs`，或 `setup` 授權時沒同意「傳送電子郵件」。照步驟 5 第 6 點更新並重新授權，再到結算頁按重新寄送；也可先手動匯出 CSV。確認建場時自動寄送開關是開的。
- **即時示範選不到畫面**：需桌面瀏覽器；Mac 第一次要到「系統設定 → 隱私權與安全性 → 螢幕錄製」允許瀏覽器。iPad Safari 單機無法擷取其他 App，請接線電腦用 QuickTime 視窗。
- **圖片顯示不出來**：Drive 縮圖偶爾回 429，稍等重新整理即可；確認 Drive 檔案是「知道連結的人可檢視」。

## 完成後交給使用者的資訊

- 網站網址：`https://<projectId>.web.app`
- Firebase Console 連結（管理資料與帳號）
- 使用方式：登入 → 建立新牆 → 把牆面連結給學生（學生免登入）
- 提醒：已認領的牆只有牆主能刪貼文改設定；不要在牆上放機密或個資；留言可開啟「需登入 Google」開關
- 競賽用法：先在同一區段建好測驗卡 → 牆面按「🏆 競賽」→ 學生掃 QR 或在首頁輸入 PIN 加入 → 主持公布答案、排行榜、頒獎台；成績 CSV 可匯出並自動寄牆主 email（見步驟 5）
- 之後想讓 AI 直接建牆發文（含幫你出競賽測驗題），可再安裝 repo 內的 `ai-posting-skill/` 技能包
