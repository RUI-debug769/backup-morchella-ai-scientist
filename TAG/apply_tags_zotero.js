/**
 * Zotero Tag Batch Apply Script
 * ---------------------------------------
 * 用法:
 *   1. 打开 Zotero
 *   2. Tools → Developer → Run JavaScript
 *   3. 把此文件内容粘贴进去
 *   4. 修改下面的 csvPath 为实际路径（注意 Windows 路径要用 \\ 或 /）
 *   5. 点击 Run
 *
 * 功能: 读取 tag_report_v3.csv，按 Key 匹配 Zotero 中已有条目，
 *       将 CSV 中的 Manual Tags 写入 Zotero（保留用户原有 Tag，追加新 Tag）
 */

var csvPath = "C:/Users/26404/Desktop/tag_report_v3.csv";

// ─── Read CSV ──────────────────────────────────────────────
var Zotero = Components.classes["@zotero.org/Zotero;1"]
    .getService(Components.interfaces.nsISupports).wrappedJSObject;

var file = await Zotero.File.getFileContents(csvPath);
var lines = file.split('\n');
var headers = lines[0].replace(/^"|"$/g, '').split('","');

// Find column indices
var keyIdx = headers.indexOf('Key');
var tagsIdx = headers.indexOf('Manual Tags');
var speciesIdx = headers.indexOf('_Species');
var methodIdx = headers.indexOf('_Method');
var targetIdx = headers.indexOf('_Target');

if (keyIdx === -1 || (tagsIdx === -1 && speciesIdx === -1)) {
    throw new Error('CSV missing required columns. Found: ' + headers.join(', '));
}

// ─── Process ───────────────────────────────────────────────
var updated = 0;
var skipped = 0;
var errors = [];

for (var i = 1; i < lines.length; i++) {
    if (!lines[i].trim()) continue;

    // Parse CSV line (handle quoted fields)
    var vals = [];
    var inQuote = false;
    var current = '';
    for (var c = 0; c < lines[i].length; c++) {
        var ch = lines[i][c];
        if (ch === '"') {
            inQuote = !inQuote;
        } else if (ch === ',' && !inQuote) {
            vals.push(current);
            current = '';
        } else {
            current += ch;
        }
    }
    vals.push(current);

    var key = vals[keyIdx] || '';
    if (!key) { skipped++; continue; }

    // Get tags from CSV (Manual Tags column OR _Species + _Method + _Target)
    var csvTags = '';
    if (tagsIdx !== -1 && vals[tagsIdx]) {
        csvTags = vals[tagsIdx];
    } else {
        var parts = [];
        if (speciesIdx !== -1 && vals[speciesIdx]) parts.push(vals[speciesIdx]);
        if (methodIdx !== -1 && vals[methodIdx]) parts.push(vals[methodIdx]);
        if (targetIdx !== -1 && vals[targetIdx]) parts.push(vals[targetIdx]);
        csvTags = parts.join('; ');
    }

    if (!csvTags.trim()) { skipped++; continue; }

    // Find item in Zotero by Key
    var item = Zotero.Items.getByLibraryAndKey(1, key); // Library ID 1 = user library
    if (!item) {
        // Try searching all libraries
        var allItems = await Zotero.Items.getAll();
        item = allItems.find(function(it) { return it.key === key; });
    }

    if (!item) {
        errors.push('Not found: ' + key);
        skipped++;
        continue;
    }

    // Parse new tags
    var newTags = csvTags.split(';').map(function(t) { return t.trim(); }).filter(Boolean);

    // Get existing tags
    var existingTags = [];
    var itemTags = item.getTags();
    for (var t = 0; t < itemTags.length; t++) {
        existingTags.push(itemTags[t].tag);
    }

    // Merge: keep all existing user tags + add new auto-tags
    var allTags = existingTags.slice();
    for (var n = 0; n < newTags.length; n++) {
        if (allTags.indexOf(newTags[n]) === -1) {
            allTags.push(newTags[n]);
        }
    }

    // Apply
    item.setTags(allTags);
    await item.saveTx();
    updated++;

    if (updated % 200 === 0) {
        Zotero.debug('Updated ' + updated + ' items...');
    }
}

// ─── Report ─────────────────────────────────────────────────
var msg = '=== Tag Import Complete ===\n' +
          'Updated: ' + updated + '\n' +
          'Skipped: ' + skipped + '\n';
if (errors.length > 0) {
    msg += 'Errors (' + errors.length + '):\n' + errors.slice(0, 10).join('\n');
}
Zotero.debug(msg);
return msg;
