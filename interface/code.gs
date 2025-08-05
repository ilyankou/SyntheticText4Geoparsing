const SHEET_ID   = '1Bqz0t5jFD_BYZusjNIyaCV06GQy4LdmirIye5BJmbo0';
const SHEET_NAME = 'Final';

function doGet(e) {
  const ss        = SpreadsheetApp.openById(SHEET_ID);
  const sheet     = ss.getSheetByName(SHEET_NAME);
  const action    = e.parameter.action;
  const callback  = e.parameter.callback || '';
  const data      = sheet.getDataRange().getValues();
  const headers   = data.shift();              // drop header row
  const rows      = data;                      
  const idToRow   = rows.reduce((m, r, i) => {
    if (r[0]) m[String(r[0])] = i + 2;         // map id → sheet row#
    return m;
  }, {});

  let payload = {};

  switch (action) {
    case 'bulk_get':
      const reviews = {};
      rows.forEach(r => {
        const [id, reviewer, status, ...flagsAndNote] = r.map(String);
        if (!id) return;
        
        // Extract flags (first 6 elements) and note (7th element)
        const flags = flagsAndNote.slice(0, 6);
        const note = flagsAndNote[6] || '';
        
        reviews[id] = {
          reviewer,
          status,
          note,
          spatial:     flags[0] === '🚫',
          placeholder: flags[1] === '🚫',
          anomalies:   flags[2] === '🚫',
          missing:     flags[3] === '🚫',
          overclass:   flags[4] === '🚫',
          spans:       flags[5] === '🚫'
        };
      });
      payload = { reviews };
      break;

    case 'bulk_post':
      const reviewsData = JSON.parse(decodeURIComponent(e.parameter.reviews));
      const boolCell    = v => v ? '🚫' : '';
      
      Object.entries(reviewsData).forEach(([id, rev]) => {
        const values = [
          rev.reviewer,
          rev.status,
          boolCell(rev.spatial),
          boolCell(rev.placeholder),
          boolCell(rev.anomalies),
          boolCell(rev.missing),
          boolCell(rev.overclass),
          boolCell(rev.spans),
          rev.note || ''  // Add note as the last column
        ];
        
        if (idToRow[id]) {
          sheet.getRange(idToRow[id], 2, 1, values.length).setValues([values]);
        } else {
          sheet.appendRow([id, ...values]);
        }
      });
      payload = { result: 'OK', count: Object.keys(reviewsData).length };
      break;

    case 'post':
      const id       = e.parameter.id;
      const reviewer = e.parameter.reviewer || '';
      const status   = e.parameter.status;
      const note     = e.parameter.note || '';
      const flags    = ['spatial','placeholder','anomalies','missing','overclass','spans']
        .map(key => e.parameter[key] === 'true' ? '🚫' : '');
      
      const rowVals  = [reviewer, status, ...flags, note];
      
      if (idToRow[id]) {
        sheet.getRange(idToRow[id], 2, 1, rowVals.length).setValues([rowVals]);
      } else {
        sheet.appendRow([id, ...rowVals]);
      }
      payload = { result: 'OK' };
      break;

    default:
      payload = { error: 'Unknown action: ' + action };
  }

  const json = JSON.stringify(payload);
  return ContentService
    .createTextOutput(`${callback}(${json})`)
    .setMimeType(ContentService.MimeType.JAVASCRIPT);
}