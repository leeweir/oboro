import {Spirit,Button} from '../web/schema.js'
import {createMatch} from '../web/core.js'
import {readFileSync,writeFileSync} from 'node:fs'
const game=await createMatch(readFileSync('web/duel.wasm'))
game.skip()
const frames=[]
for(let i=0;i<221;i++){
  game.advance(1/120,0,0,i===0?Button.Special:0,0)
  game.sample()
  if(i%2===0&&game.companion[Spirit.Glow]>.011)frames.push(Array.from(game.companion))
}
writeFileSync('.tools/spirit.json',JSON.stringify({parents:[...game.spiritParents],frames}))

