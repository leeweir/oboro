import { execFileSync } from "node:child_process"
import { existsSync, mkdirSync, readFileSync, writeFileSync } from "node:fs"
import {frameSchema} from './frame-schema.mjs'
const run=(name,args)=>execFileSync(name,args,{stdio:"inherit"})
mkdirSync(".tools",{recursive:true})
const {id,code}=frameSchema()
run(process.env.CXX || 'clang++',['--target=wasm32','-std=c++17','-ffreestanding','-fno-exceptions','-fno-rtti','-DOBORO_LAYOUT_ID='+id+'u','-O3','-c','tools/wasm.cpp','-o','.tools/duel.o'])
const zig='.tools/node_modules/@oven/zig-darwin-arm64/zig'
const args=['--no-entry','--allow-undefined','--export-memory','--export=__wasm_call_ctors',...['layoutId','advance','echo','framing','ruins','restart','sample','ribbon','waves','skip','spiritParents','companion','photo','parents','bones'].map(k=>'--export='+k),'.tools/duel.o','-o','web/duel.wasm']
if (existsSync('.tools/emsdk/upstream/bin/wasm-ld')) run('.tools/emsdk/upstream/bin/wasm-ld',args)
else if (existsSync(zig)) run(zig,['wasm-ld',...args])
else run(process.env.WASM_LD || 'wasm-ld',args)
if(!existsSync('web/schema.js')||readFileSync('web/schema.js','utf8')!==code)writeFileSync('web/schema.js',code)
