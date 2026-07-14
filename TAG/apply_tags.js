// Copy this entire file → Zotero → Tools → Developer → Run JavaScript → Paste → Run
var csvPath = "C:/Users/26404/Desktop/Morchella_AI_Scientist/TAG/tag_report_v3.csv";
var Zotero = Components.classes["@zotero.org/Zotero;1"].getService(Components.interfaces.nsISupports).wrappedJSObject;

var file = await Zotero.File.getFileContents(csvPath);
var lines = file.split('\n');
var headers = lines[0].replace(/^"|"$/g,'').split('","');
var ki = headers.indexOf('Key'), mi = headers.indexOf('_Method'), si = headers.indexOf('_Species'), ti = headers.indexOf('_Target');

var updated = 0, skipped = 0;
for (var i = 1; i < lines.length; i++) {
    if (!lines[i].trim()) continue;
    var vals = lines[i].match(/(".*?"|[^",\s]+)(?=\s*,|\s*$)/g) || [];
    var key = vals[ki] ? vals[ki].replace(/"/g,'') : '';
    if (!key) { skipped++; continue; }

    var newTags = [];
    [si, mi, ti].forEach(function(idx) {
        if (idx >= 0 && vals[idx]) {
            vals[idx].replace(/"/g,'').split(';').forEach(function(t) {
                var tag = t.trim();
                if (tag) newTags.push(tag);
            });
        }
    });
    if (!newTags.length) { skipped++; continue; }

    var item = Zotero.Items.getByLibraryAndKey(1, key);
    if (!item) { skipped++; continue; }

    var existing = item.getTags().map(function(t) { return t.tag; });
    newTags.forEach(function(t) { if (existing.indexOf(t) === -1) existing.push(t); });
    item.setTags(existing);
    await item.saveTx();
    updated++;
    if (updated % 200 === 0) Zotero.debug('Updated ' + updated + '...');
}
return 'Done. Updated: ' + updated + ', Skipped: ' + skipped;
