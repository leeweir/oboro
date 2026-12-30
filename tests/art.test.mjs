import {Stat,Bone,Action,Attack,Joint,Spirit,Relic} from '../web/schema.js'
import test from 'node:test'
import assert from 'node:assert/strict'
import {readFileSync} from 'node:fs'
import {gunzipSync} from 'node:zlib'
import {Object3D,PerspectiveCamera,Vector3} from 'three'
import {rehearsal} from '../tools/rehearsal.mjs'
import {createMatch} from '../web/core.js'

const run=()=>createMatch(readFileSync('web/duel.wasm'))
const step=(g,attack=0)=>{g.advance(1/120,0,0,attack,0);g.sample()}
function hierarchy(parents){
  const group=new Object3D(),nodes=[]
  for(let parent of parents){
    assert(parent>=-1&&parent<nodes.length)
    const j=new Object3D()
    ;(parent<0?group:nodes[parent]).add(j)
    nodes.push(j)
  }
  return function sample(values,start=0){
    for(let j=0;j<nodes.length;j++){
      let k=start+Joint.Stride*j
      nodes[j].position.fromArray(values,k)
      nodes[j].rotation.set(values[k+3],values[k+4],values[k+5],'YXZ')
    }
    group.updateMatrixWorld(true)
    return nodes
  }
}
test('the sword guard and the moving scabbard share an axis until the tip clears',async()=>{
  const g=await run(),pose=hierarchy(g.parents)
  let minimum=2,miss=0
  for(let i=0;i<127;i++){
    step(g)
    const bones=pose(g.poses)
    const mouth=bones[Bone.Katana].worldToLocal(bones[Bone.Saya].getWorldPosition(new Vector3()))
    const pull=Math.min(1,Math.max(0,(mouth.x-.153)/1.216))
    miss=Math.max(miss,Math.abs(mouth.z),Math.abs(mouth.y-.051*pull*pull))
    const sword=bones[Bone.Katana].getWorldPosition(new Vector3())
    const end=bones[Bone.Katana].localToWorld(new Vector3(1.331,.04,0))
    const v=end.sub(sword)
    const center=bones[Bone.Body].getWorldPosition(new Vector3())
    const a=sword.sub(center)
    const frac=Math.min(1,Math.max(.1,-(v.x*a.x+v.z*a.z)/(v.x*v.x+v.z*v.z)))
    minimum=Math.min(minimum,Math.hypot(a.x+frac*v.x,a.z+frac*v.z))
    if(i===0)assert(mouth.x>.145&&mouth.x<.164)
    if(i===126)assert(mouth.x>1.335)
  }
  assert(miss<.012,'maximum missed throat alignment '+miss)
  assert(minimum>.233,'waist clearance '+minimum)
})
test('the summoned fox has a bounded lifetime and real limb and tail articulation',async()=>{
  const g=await run(),pose=hierarchy(g.spiritParents)
  let seen=0,maxY=0,span=0,first=null,tethered=0
  for(let i=0;i<360;i++){
    step(g,i===0?8:0)
    const values=g.companion
    assert(values.every(Number.isFinite))
    if(values[Spirit.Glow]>.1){
      const j=pose(values)
      const p=n=>j[n].getWorldPosition(new Vector3())
      maxY=Math.max(maxY,p(1).y)
      if(!first)first=p(1)
      span=Math.max(span,first.distanceTo(p(1)))
      if(values[Spirit.Phase]>.4&&values[Spirit.Phase]<.6){
        assert(p(20).distanceTo(p(32))>.19)
        assert(p(5).distanceTo(p(14))>.28)
      }
      if(g.stats[Stat.BindAge]>.33&&g.stats[Stat.BindAge]<1){
        const enemy=g.count*Joint.Stride
        assert(Math.hypot(values[0]-g.poses[enemy],values[2]-g.poses[enemy+2])<1.61)
        tethered++
      }
      seen++
    }
  }
  assert(tethered>60&&seen>202&&seen<320)
  assert(maxY>1.8&&span>5)
  assert.equal(g.companion[Spirit.Glow],0)
})
test('victory calls the fox back, plants each paw and keeps all three tail tips in the last shot',async()=>{
  const g=await run(),pose=hierarchy(g.spiritParents),s=g.stats
  const act=rehearsal('reel')
  let returned=0,before=0,after=0,rest=null,seen=0
  const cam=new PerspectiveCamera(45,16/9,.01,1000)
  for(let tick=0;tick<120*75;tick++){
    g.advance(1/120,...(tick>=593?act(s,tick-593):[0,0,0,0]))
    g.sample()
    if(!s[Stat.Result])continue
    assert.equal(s[Stat.Result],1)
    if(s[Stat.EndTime]>2.48){
      const data=g.companion
      assert(data[Spirit.Glow]>.99)
      const j=pose(data)
      const world=(n,z=0)=>j[n].localToWorld(new Vector3(0,0,z))
      if(s[Stat.EndTime]<2.73)before=Math.max(before,world(2).y)
      if(s[Stat.EndTime]>3.48)after=Math.max(after,world(2).y)
      if(s[Stat.EndTime]>3.07){
        const pads=Array.from({length:4},(_,i)=>world(Spirit.FirstPaw+i*Spirit.PawStride))
        if(!rest)rest=pads
        pads.forEach((p,i)=>{
          assert(Math.abs(p.y-.09)<.003,'paw height '+p.y)
          assert(p.distanceTo(rest[i])<.004,'foot slides while bowing')
        })
        returned++
      }
      if(s[Stat.EndTime]>3.39&&s[Stat.EndTime]<3.68){
        cam.position.fromArray(s,Stat.CameraX)
        cam.rotation.set(-s[Stat.CameraPitch],-s[Stat.CameraYaw],0,'YXZ')
        cam.fov=s[Stat.CameraFov]
        cam.updateProjectionMatrix()
        cam.updateMatrixWorld()
        const plumes=Array.from({length:3},(_,i)=>world(Spirit.FirstTailTip+i*Spirit.TailStride,.473).project(cam))
        for(const tip of plumes)assert(Math.abs(tip.x)<.864&&Math.abs(tip.y)<.77)
        assert(Math.abs(plumes[0].x-plumes[1].x)>.19)
        assert(Math.abs(plumes[1].x-plumes[2].x)>.23)
        seen++
      }
    }
    if(s[Stat.EndTime]>=s[Stat.EndingLength])break
  }
  assert(returned>84&&seen>27)
  assert(after>.72&&before-after>.143)
  g.reset();g.sample()
  assert.equal(g.companion[Spirit.Glow],0)
  assert.equal(s[Stat.Result],0)
})
test('baked Blender sections, palette, geometry and joints are compatible with both runtimes',async()=>{
  const g=await run()
  const materials=JSON.parse(readFileSync('Content/Stage/Materials.json')).materials
  assert.equal(materials.length,20)
  const lords=['Tengu','Yuki','Raijin']
  let triangles=0
  for(const name of ['Sanctuary','Warriors','Spirit','Ruins',...lords]){
    const start=triangles
    const data=readFileSync('Content/Stage/'+name+'.meshbin')
    assert(data.equals(gunzipSync(readFileSync('Content/Stage/'+name+'.meshbin.gz'))))
    assert.equal(data.readUInt32LE(),0x4f425232)
    const sections=data.readUInt32LE(4),lamps=data.readUInt32LE(8)
    assert(sections>0&&sections<1024)
    if(name==='Sanctuary')assert(lamps>2)
    const used=new Set()
    let at=12
    for(let section=0;section<sections;section++){
      const bone=data.readInt32LE(at),id=data.readInt32LE(at+4)
      const v=data.readUInt32LE(at+8),i=data.readUInt32LE(at+12)
      assert(materials[id]&&materials[id].id===id)
      assert(v>2&&i>2&&!(i%3))
      if(name==='Sanctuary')assert.equal(bone,-1)
      if(name==='Ruins')assert(bone>=0&&bone<Relic.Count)
      if(name==='Warriors')assert(bone>=0&&bone<g.count*2)
      if(lords.includes(name))assert(bone>=g.count&&bone<g.count*2)
      if(name==='Spirit')assert(bone>=2*g.count&&bone<2*g.count+g.spiritParents.length)
      used.add(bone)
      at+=16
      for(let n=0;n<v;n++,at+=24)
        if(!Number.isFinite(data.readFloatLE(at)+data.readFloatLE(at+4)+data.readFloatLE(at+8)))assert.fail('bad vertex')
      const width=v<65536?2:4
      for(let n=0;n<i;n++,at+=width){
        const idx=width===2?data.readUInt16LE(at):data.readUInt32LE(at)
        if(idx>=v)assert.fail('bad index')
      }
      triangles+=i/3
    }
    assert.equal(data.length,at+16*lamps)
    if(lords.includes(name)){
      assert(triangles-start>100000&&triangles-start<220000)
      for(const joint of [Bone.Body,Bone.Head,Bone.Katana,Bone.LFoot,Bone.RFoot])
        assert(used.has(g.count+joint),name+' missing joint '+joint)
    }
    if(name==='Ruins')assert.equal(used.size,Relic.Count)
    if(name==='Warriors')for(const j of [Bone.Wheel,Bone.HighLeftBlade,Bone.HighRightBlade,Bone.LowLeftBlade,Bone.LowRightBlade])assert(used.has(g.count+j))
  }
  assert(triangles>1000000)
})

test('the five public orthographic plates have valid cuts and contain no local file stamp',()=>{
  const slices=JSON.parse(readFileSync('Art/UI/Trials/angles.json','utf8'))
  for(const name of ['Sakuya','Akaki','Tengu','Yuki','Raijin']){
    const cuts=slices[name]
    assert.equal(cuts.length,4)
    assert(cuts[0]===0&&cuts[1]>0&&cuts[1]<cuts[2]&&cuts[2]<1&&cuts[3]===1)
    const files=['Showcase/V3/'+name+'-views.jpg']
    if(name!=='Sakuya')files.push('Art/UI/Trials/'+name+'.jpg')
    for(const path of files){
      const bytes=readFileSync(path)
      assert.equal(bytes.readUInt16BE(0),0xffd8)
      assert(!bytes.includes('Blender:File:')&&!bytes.includes('/Users/')&&!bytes.includes('/home/'),path)
    }
  }
})

test('UE Frostbride ships complete native motion and both illustrated selection assets',()=>{
  const dir='Content/Oboro/Frost/'
  for(const key of ['DA_Frost','SK_Frostbride','SKEL_Frost','T_Asanoha','T_Plum',
      ...'Arrival Vigil Glide Crescent Return Whitefall Eclipse Needle Snow_R Snow_L Whiteout Thaw Stagger_R Stagger_L Kneel Ascend Mirror Fallen Triumph'.split(' ').map(key=>'A_Frost_'+key),
      ...'Damask Eyes Glacier Obi Porcelain Rime Silver Skin Tress'.split(' ').map(key=>'M_Frost_'+key)]){
    const data=readFileSync(dir+key+'.uasset')
    assert.equal(data.readUInt32LE(0),0x9e2a83c1,key)
  }
  for(const [file,w,h] of [['Frost.jpg',600,750],['Frost-views.jpg',3*896,1120]]){
    checkPlate(file,w,h)
  }
})
test('UE guardian selections point to native skins, skeletons, materials and original art plates',()=>{
  const materials='Banner Edge Jade Lacquer Light Metal Patina Silk Skin Tress Wing'.split(' ')
  function asset(name){
    const chunk=readFileSync('Content/Oboro/Guardians/'+name+'.uasset')
    assert.equal(chunk.readUInt32LE(0),0x9e2a83c1,name)
    return chunk
  }
  for(const key of materials)asset('M_Ward_'+key)
  checkPlate('Guardians/Overture.jpg',2240,1260)
  for(const [key,h] of Object.entries({Sakuya:730,Akaki:954,Tengu:716,Raijin:924})){
    const skin=asset('SK_'+key)
    asset('SKEL_'+key)
    assert(skin.includes('SKEL_'+key)&&skin.includes('M_Ward_'),key)
    assert(!skin.includes('/Users/')&&!skin.includes('/home/'),key)
    if(key!=='Sakuya')checkPlate('Guardians/'+key+'.jpg',600,750)
    checkPlate('Guardians/'+key+'-views.jpg',3600,h)
  }
})
function checkPlate(file,w,h){
    const data=readFileSync('Art/UI/Trials/'+file)
    assert.equal(data.readUInt16BE(0),0xffd8)
    assert(!data.includes('Blender:File:')&&!data.includes('/Users/')&&!data.includes('/home/'),file)
    // Baseline or progressive JPEG, SOF defines the plate rather than its thumbnail.
    let offset=2
    while(offset<data.length-10&&![0xffc0,0xffc2].includes(data.readUInt16BE(offset)))
      offset+=data.readUInt16BE(offset+2)+2
    assert.deepEqual([data.readUInt16BE(offset+7),data.readUInt16BE(offset+5)],[w,h],file)
}
