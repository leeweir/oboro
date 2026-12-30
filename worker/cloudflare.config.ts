import {bindings,defineConfig} from 'cf/config'

// Pass the existing D1 identifier at deploy time. Never publish credentials or
// provision a new database automatically as a side effect of a Pages push.
export default defineConfig({
  worker:{
    name:'oboro-ranks',
    compatibilityDate:'2026-12-01',
    entrypoint:'./index.js',
    workersDev:true,
    previewUrls:false,
    observability:{enabled:false},
    env:{
      DB:bindings.d1({id:process.env.OBORO_D1_ID,name:'oboro-ranks'}),
      READS:bindings.rateLimit({namespace:'31301',simple:{period:60,limit:90}}),
      WRITES:bindings.rateLimit({namespace:'31302',simple:{period:60,limit:10}})
    }
  }
})
