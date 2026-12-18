import Ajv from 'ajv'
import {readFileSync} from 'node:fs'
const schema=JSON.parse(readFileSync(new URL('./v1.json',import.meta.url),'utf8'))
const valid=new Ajv({strict:false,strictNumbers:true}).compile(schema)
function finite(x:unknown):boolean {
  if(typeof x==='number') return Number.isFinite(x)
  return !x || typeof x!=='object' || Object.values(x).every(finite)
}
export function check(records:Record<string,unknown>[]){
  const seen=new Set()
  for(const [index,r] of records.entries()){
    if(!finite(r)||!valid(r)||seen.has(r.id)) return {code:'invalid_record',index}
    seen.add(r.id)
  }
  return null
}
if(import.meta.main){
  const cases=JSON.parse(readFileSync(new URL('./vectors.json',import.meta.url),'utf8'))
  if(!check([{...cases[0][0],extra:Infinity}])) throw Error('nonfinite')
  console.log(JSON.stringify(cases.map(check)))
}
