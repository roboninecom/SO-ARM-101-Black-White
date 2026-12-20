import fs from 'node:fs/promises'
import {createRequire} from 'node:module'
import {pathToFileURL} from 'node:url'
import {join} from 'node:path'
import {homedir} from 'node:os'

const runtime = join(homedir(), '.cache/codex-runtimes/codex-primary-runtime/dependencies/node')
const require = createRequire(import.meta.url)
const modulePath = require.resolve('@oai/artifact-tool', {paths:[runtime, process.cwd()]})
const {FileBlob, SpreadsheetFile} = await import(pathToFileURL(modulePath))
const book = await SpreadsheetFile.importXlsx(await FileBlob.load('steps.xlsx'))
const sheet = book.worksheets.getItem('Шаги')
const data = JSON.parse(await fs.readFile('steps.json','utf8'))
const rows = []
function pairs(items, size) {
  const cells = Object.entries(items).flat()
  if (cells.length > size*2) throw Error('Extend the workbook columns for '+JSON.stringify(items))
  return cells.concat(Array(size*2-cells.length).fill(null))
}
for (const [arm, steps] of Object.entries(data)) {
  for (const [index,s] of steps.entries()) {
    const prep = s.preparation ?? {}
    if (Object.keys(prep).some(k=>k!=='M3×6')) throw Error('Unknown preparation hardware')
    rows.push([arm,s.id,...pairs(s.parts,3),...pairs(s.hardware,3),s.reference,
      JSON.stringify(s.view),index+1,s.servo_id??null,prep['M3×6']??null])
  }
}
const range = address => sheet.getRange(address)
const last = rows.length+5
range('B5:T'+Math.max(last,sheet.getUsedRange().values.length+1)).clear({applyTo:'contents'})
range('B5:T5').values = [['Рука','Шаг','Деталь 1','Шт. 1','Деталь 2','Шт. 2','Деталь 3','Шт. 3',
  'Крепёж 1','Кол. 1','Крепёж 2','Кол. 2','Крепёж 3','Кол. 3','Иллюстрация','Вид (JSON)','Шаг в PDF','ID сервы','М3×6 при подготовке']]
range('B6:T'+last).values=rows
range('B2:T2').format.borders={bottom:{style:'thin',color:'#B6CDDE'}}
range('B5:T5').format={fill:'#F2F2F2',font:{name:'Helvetica Neue',size:10,bold:true,color:'#233B50'},horizontalAlignment:'center'}
range('B5:T'+last).format.verticalAlignment='center'
range('B5:T'+last).format.rowHeight=14
const widths=[15,9,23,9,20,9,17,9,14,10,14,10,14,10,26,17,13,13,26]
for(const [i,width] of widths.entries()){
  const col=sheet.getRangeByIndexes(5,i+1,rows.length,1)
  const numeric=[3,5,7,9,11,13,16,17,18].includes(i)
  col.format.columnWidth=width
  col.format.horizontalAlignment=numeric?'center':'left'
  col.setNumberFormat(numeric?'0':'General')
}
for(const [i,row] of rows.entries()){
  const r=i+6
  range('B'+r+':T'+r).format={fill:i%2?'#FFFFFF':'#F0F5F8',font:{name:'Helvetica Neue',size:10,color:'#233B50'}}
  range('B'+r+':C'+r).format.fill=row[0]==='Follower'?'#DCEBF1':'#F7EBCF'
  range('B'+r+':C'+r).format.font.bold=true
}
sheet.freezePanes.freezeRows(5)
book.recalculate()
if (process.argv.includes('--preview')) {
  console.log((await book.inspect({kind:'region',sheetId:'Шаги',range:'B25:T28',maxChars:450})).ndjson)
  const img=await book.render({sheetName:'Шаги',range:'A1:T'+last,scale:.75})
  await fs.writeFile('_preview/steps.png',new Uint8Array(await img.arrayBuffer()))
}
await (await SpreadsheetFile.exportXlsx(book)).save(process.argv[2])
