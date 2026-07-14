// Diagnostic: explore Zotero 7 global API in Run JavaScript context
var report = [];

// 1. Check global objects
report.push('=== Global Objects ===');
['Zotero','ZoteroPane','ZoteroDB','Zotero_File','IOUtils','OS','Services','Components','ChromeUtils'].forEach(function(name) {
    var t = typeof eval('typeof ' + name + ' !== "undefined" ? ' + name + ' : undefined');
    try {
        var v = eval(name);
        if (v !== undefined) {
            report.push(name + ': type=' + t + ', string=' + String(v).substring(0, 80));
            // List keys if object
            if (t === 'object' && v !== null) {
                var keys = Object.keys(v).slice(0, 20);
                report.push('  keys: ' + keys.join(', '));
            }
        } else {
            report.push(name + ': undefined');
        }
    } catch(e) {
        report.push(name + ': ERROR - ' + e.message);
    }
});

// 2. Try Zotero object
report.push('');
report.push('=== Zotero details ===');
try {
    report.push('Zotero.version: ' + Zotero.version);
    report.push('Zotero.Items: ' + typeof Zotero.Items);
    report.push('Zotero.Items.getByLibraryAndKey: ' + typeof Zotero.Items.getByLibraryAndKey);
    report.push('Zotero.Tags: ' + typeof Zotero.Tags);
    report.push('Zotero.File: ' + typeof Zotero.File);

    // List Zotero.File methods
    if (Zotero.File) {
        var fm = [];
        for (var k in Zotero.File) { fm.push(k); }
        report.push('Zotero.File members: ' + fm.join(', '));
    }

    // Check Zotero.Libraries
    report.push('Zotero.Libraries: ' + typeof Zotero.Libraries);
    if (Zotero.Libraries) {
        var lib = Zotero.Libraries.get(1);
        report.push('Library 1: ' + (lib ? 'exists' : 'null'));
    }

    // Check for item access methods
    var im = [];
    for (var k in Zotero.Items) { if (typeof Zotero.Items[k] === 'function') im.push(k); }
    report.push('Zotero.Items methods: ' + im.join(', '));

} catch(e) {
    report.push('Zotero details ERROR: ' + e.message);
}

// 3. Check file reading
report.push('');
report.push('=== File reading ===');
var testPath = 'C:/Users/26404/Desktop/Morchella_AI_Scientist/TAG/diagnose.js';
try {
    if (typeof Zotero !== 'undefined' && Zotero.File && Zotero.File.getContentsAsync) {
        report.push('Trying Zotero.File.getContentsAsync...');
        Zotero.File.getContentsAsync(testPath).then(function(content) {
            report.push('File read OK via getContentsAsync, length: ' + content.length);
        }).catch(function(e) {
            report.push('getContentsAsync ERROR: ' + e.message);
        });
    }
} catch(e) {
    report.push('File test ERROR: ' + e.message);
}

// 4. Check fetch availability
report.push('');
report.push('=== Network/IO ===');
report.push('typeof fetch: ' + typeof fetch);
report.push('typeof XMLHttpRequest: ' + typeof XMLHttpRequest);

// 5. Check import paths
report.push('');
report.push('=== Known import paths ===');
try {
    var paths = [
        'resource://zotero/modules/zotero.jsm',
        'chrome://zotero/content/zotero.js',
    ];
    paths.forEach(function(p) {
        report.push(p + ': checking...');
    });
} catch(e) {}

report.join('\n');
