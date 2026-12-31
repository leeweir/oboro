import test from 'node:test'
import assert from 'node:assert/strict'
import {defaults,readSettings,writeSettings,normalize,bindings,assignKey,keyLabel,ACTIONS,STORAGE_KEY} from '../web/settings.js'
import {Button} from '../web/schema.js'
import {records} from '../web/trials/record.js'

test('settings survive storage and reject malformed values',()=>{
  const storage=new Map()
  const fake={getItem:k=>storage.get(k)??null,setItem:(k,v)=>storage.set(k,v)}
  assert.deepEqual(readSettings(fake),defaults())
  storage.set(STORAGE_KEY,'{broken')
  assert.deepEqual(readSettings(fake),defaults())
  const saved=writeSettings(fake,{volume:250,music:-4,sfx:'x',shake:false,motion:'off',colorblind:true,flash:'calm',touch:'large',keys:{attack:'KeyZ',guard:'KeyZ'}})
  assert.equal(saved.volume,100);assert.equal(saved.music,0);assert.equal(saved.sfx,100)
  assert.equal(saved.shake,false);assert.equal(saved.motion,'off');assert.equal(saved.colorblind,true)
  assert.equal(saved.flash,'calm');assert.equal(saved.touch,'large')
  const odd=normalize({flash:'strobe',touch:'huge'})
  assert.equal(odd.flash,'full');assert.equal(odd.touch,'normal')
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

test('nicknames strip invisible characters and reject reserved names',()=>{
  const codec=records()
  assert.deepEqual(codec.nickname('  剑 客_1.0  '),{value:'剑 客_1.0',issue:''})
  assert.equal(codec.nickname('a\u200bb').value,'ab')
  assert.equal(codec.nickname('').value,'')
  assert.match(codec.nickname('官方客服').issue,/不可用/)
  assert.match(codec.nickname('x@y').issue,/只能使用/)
  assert.equal(codec.nickname('x@y').value,'x@y')
  assert.equal([...codec.nickname('abcdefghijklmnop').value].length,12)
})
