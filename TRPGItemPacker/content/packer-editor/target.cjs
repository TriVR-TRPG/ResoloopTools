const fs = require('node:fs');
const path = require('node:path');
const version = fs.readFileSync(path.join(__dirname,'../../VERSION'),'utf8').trim();
if (!/^(?:0|[1-9]\d*)(?:\.(?:0|[1-9]\d*)){2}(?:-dev)?$/.test(version))
  throw Error('Expected MAJOR.MINOR.PATCH or MAJOR.MINOR.PATCH-dev in VERSION');
const catalog = require('../../../shared/images.json');
function mask(id) {
  const file = catalog.masks[id];
  if (!file) throw Error('Missing '+id+' in shared/images.json');
  return {kind:'texture',source:'../../../shared/'+file};
}
module.exports = {
  templateName:'TRPGItemPacker by hamadori V2.1', itemName:'TRPGItemPacker V'+version,
  version, suffix:'team', mask, logo:catalog.trivrLogo, grabIcon:catalog.icons.grab, pinIcon:catalog.icons.pin
};
