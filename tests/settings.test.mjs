import test from 'node:test'
import assert from 'node:assert/strict'
import {defaults,readSettings,writeSettings,normalize,bindings,assignKey,keyLabel,ACTIONS,STORAGE_KEY} from '../web/settings.js'
import {Button} from '../web/schema.js'

test('settings survive storage and reject malformed values',()=>{
  const storage=new Map()
  const fake={getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v)}
  assert.deepEqual(readSettings(fake),defaults())
  storage.set(STORAGE_KEY,'{broken')
  assert.deepEqual(readSettings(fake),defaults())
  const saved=writeSettings(fake,{volume:250,music:-4,sfx:'x',shake:false,motion:'off',colorblind:true,keys:{attack:'KeyZ',guard:'KeyZ'}})
  assert.equal(saved.volume,100);assert.equal(saved.music,0);assert.equal(saved.sfx,100)
  assert.equal(saved.shake,false);assert.equal(saved.motion,'off');assert.equal(saved.colorblind,true)
  assert.equal(saved.keys.attack,'KeyZ');assert.equal(saved.keys.guard,'KeyK')
  assert.deepEqual(readSettings(fake),saved)
})
test('bindings map unique keys to buttons and reject reserved choices',()=>{
  const settings=defaults()
  assert.deepEqual(bindings(settings),{KeyJ:Button.Strike,KeyK:Button.Deflect,Space:Button.Evade,KeyL:Button.Heavy,KeyQ:Button.Special})
  assert.equal(assignKey(settings,'guard','KeyW'),false)
  assert.equal(assignKey(settings,'guard','KeyC'),false)
  assert.equal(assignKey(settings,'guard','KeyJ'),true)
  assert.equal(settings.keys.guard,'KeyJ');assert.equal(settings.keys.attack,'KeyK')
  assert.equal(new Set(Object.values(settings.keys)).size,ACTIONS.length)
  assert.equal(bindings(settings).KeyJ,Button.Deflect)
  assert.equal(keyLabel('KeyJ'),'J');assert.equal(keyLabel('Space'),'空格');assert.equal(keyLabel('ShiftLeft'),'左Shift')
})
test('normalization removes duplicate custom bindings without losing defaults',()=>{
  const value=normalize({keys:{attack:'KeyZ',guard:'KeyZ',dash:'Space',draw:'KeyX',art:'KeyX'}})
  assert.equal(new Set(Object.values(value.keys)).size,ACTIONS.length)
  assert.equal(value.keys.attack,'KeyZ');assert.notEqual(value.keys.guard,'KeyZ')
  assert.notEqual(value.keys.draw,value.keys.art)
  for(const action of ACTIONS)assert(value.keys[action.id])
})
