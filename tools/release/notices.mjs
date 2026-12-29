import {mkdirSync,copyFileSync} from 'node:fs'
mkdirSync('dist/licenses',{recursive:true})
for(const [input,out] of [
  ['CREDITS.md','CREDITS.md'],
  ['web/OFL.txt','licenses/OFL.txt'],
  ['node_modules/three/LICENSE','licenses/three.txt']
])copyFileSync(input,'dist/'+out)
