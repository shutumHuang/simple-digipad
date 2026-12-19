/**
* 簡易 Digipad — Google Drive 上傳 + 競賽成績寄信服務
* 以老師的 Google 帳號執行：
* 1) 學生從 Digipad 頁面上傳的檔案存進老師 Drive 的「Digipad 上傳」資料夾，
* 並自動設為「知道連結的人可檢視」。
* 2) 競賽結束時，前端送來成績 CSV，本服務用 MailApp 寄給「執行帳號本人」
* （牆主 email）。收件人一律忽略前端傳入值，只寄給自己，避免變成公開寄信跳板。
*
* 部署：script.google.com → 貼上本檔 → 部署 → 新增部署 → 網頁應用程式
* 執行身分：我（老師本人）
* 存取權：任何人
* 把產生的 /exec 網址填回 public/drive-config.js 的 DRIVE_UPLOAD_URL
* 更新既有部署：部署 → 管理部署 → 編輯 → 版本選「新版本」→ 部署（網址不變）
* 新增寄信功能後，需在編輯器手動執行一次 setup()，同意新增的寄信授權。
*/
var ROOT_FOLDER_NAME = 'Digipad 上傳';
var REPORT_DAILY_LIMIT = 30; // 每日競賽成績寄送上限，防濫用耗盡配額

function doPost(e) {
try {
var data = JSON.parse(e.postData.contents);
if (data.action === 'sendGameReport') return sendGameReport_(data);
var bytes = Utilities.base64Decode(data.dataBase64);
var blob = Utilities.newBlob(bytes, data.mimeType, data.filename);
var folder = getBoardFolder_(data.boardId || 'demo');
var file = folder.createFile(blob);
file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
return json_({ ok: true, id: file.getId(), url: file.getUrl()});
} catch (err) {
return json_({ ok: false, error: String(err && err.message || err)});
}
}

/**
* 競賽成績寄信：只寄給執行帳號本人。
* data: { action:'sendGameReport', reportId, subject, body, filename, csv}
* 同一 reportId 成功寄過就直接回 ok（duplicate:true），不重複寄。
*/
function sendGameReport_(data) {
var lock = LockService.getScriptLock();
lock.waitLock(30000);
try {
var reportId = String(data.reportId || '').replace(/[^\w\/-]/g, '').slice(0, 120);
if (!reportId) return json_({ ok: false, error: '缺少 reportId'});
var csv = String(data.csv || '');
if (!csv || csv.length > 2 * 1024 * 1024) return json_({ ok: false, error: 'CSV 內容異常或過大'});

var cache = CacheService.getScriptCache();
var cacheKey = 'report-' + Utilities.base64EncodeWebSafe(
Utilities.computeDigest(Utilities.DigestAlgorithm.SHA_256, reportId)).slice(0, 40);
if (cache.get(cacheKey)) return json_({ ok: true, duplicate: true});

// 每日上限（PropertiesService 計數，跨日自動歸零）
var props = PropertiesService.getScriptProperties();
var today = Utilities.formatDate(new Date(), Session.getScriptTimeZone(), 'yyyy-MM-dd');
var countKey = 'reportCount-' + today;
var count = Number(props.getProperty(countKey) || 0);
if (count >= REPORT_DAILY_LIMIT) return json_({ ok: false, error: '今日自動寄送已達上限，請手動匯出 CSV'});

var to = Session.getEffectiveUser().getEmail();
if (!to) return json_({ ok: false, error: '無法取得執行帳號 email'});
var filename = String(data.filename || '競賽成績.csv').replace(/[\\/:*?"<>|]/g, '-').slice(0, 120);
if (!/\.csv$/i.test(filename)) filename += '.csv';
var subject = String(data.subject || '競賽成績').replace(/[\r\n]+/g, ' ').slice(0, 150);
var body = String(data.body || '完整成績請見附件 CSV。').slice(0, 5000);
var blob = Utilities.newBlob('').setDataFromString(csv, 'UTF-8')
.setContentType('text/csv').setName(filename);
MailApp.sendEmail({ to: to, subject: subject, body: body, attachments: [blob]});

cache.put(cacheKey, 'sent', 21600); // 6 小時內同場不重寄
props.setProperty(countKey, String(count + 1));
return json_({ ok: true});
} finally {
lock.releaseLock();
}
}

function getBoardFolder_(boardId) {
var root = getOrCreateFolder_(DriveApp.getRootFolder(), ROOT_FOLDER_NAME);
return getOrCreateFolder_(root, String(boardId).replace(/[^\w-]/g, '_'));
}

function getOrCreateFolder_(parent, name) {
var it = parent.getFoldersByName(name);
return it.hasNext()? it.next(): parent.createFolder(name);
}

function json_(obj) {
return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

/** 在 Apps Script 編輯器手動執行一次，完成 Drive + 寄信授權並建立資料夾 */
function setup() {
getBoardFolder_('demo');
var quota = MailApp.getRemainingDailyQuota(); // 觸發寄信授權
Logger.log('執行帳號：' + Session.getEffectiveUser().getEmail() + '，今日剩餘寄信額度：' + quota);
}
