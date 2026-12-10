/**
 * 簡易 Digipad — Google Drive 上傳服務
 * 以老師的 Google 帳號執行：學生從 Digipad 頁面上傳的檔案會存進
 * 老師 Drive 裡的「Digipad 上傳」資料夾，並自動設為「知道連結的人可檢視」。
 *
 * 部署：script.google.com → 貼上本檔 → 部署 → 新增部署 → 網頁應用程式
 *   執行身分：我（老師本人）
 *   存取權：任何人
 * 把產生的 /exec 網址填回 public/drive-config.js 的 DRIVE_UPLOAD_URL
 */
var ROOT_FOLDER_NAME = 'Digipad 上傳';

function doPost(e) {
  try {
    var data = JSON.parse(e.postData.contents);
    var bytes = Utilities.base64Decode(data.dataBase64);
    var blob = Utilities.newBlob(bytes, data.mimeType, data.filename);
    var folder = getBoardFolder_(data.boardId || 'demo');
    var file = folder.createFile(blob);
    file.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW);
    return json_({ ok: true, id: file.getId(), url: file.getUrl() });
  } catch (err) {
    return json_({ ok: false, error: String(err && err.message || err) });
  }
}

function getBoardFolder_(boardId) {
  var root = getOrCreateFolder_(DriveApp.getRootFolder(), ROOT_FOLDER_NAME);
  return getOrCreateFolder_(root, String(boardId).replace(/[^\w-]/g, '_'));
}

function getOrCreateFolder_(parent, name) {
  var it = parent.getFoldersByName(name);
  return it.hasNext() ? it.next() : parent.createFolder(name);
}

function json_(obj) {
  return ContentService.createTextOutput(JSON.stringify(obj)).setMimeType(ContentService.MimeType.JSON);
}

/** 在 Apps Script 編輯器手動執行一次，先完成 Drive 授權並建立資料夾 */
function setup() {
  getBoardFolder_('demo');
}
