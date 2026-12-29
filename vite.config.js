import { defineConfig } from 'vite'

export default defineConfig({
  publicDir:false,
  build:{
    target:'es2022',assetsInlineLimit:0,
    rollupOptions:{output:{manualChunks:{three:['three']}}}
  },
  server:{
    fs:{deny:['**/.tools/**','**/.git/**','**/.env*','**/*.dat','**/Art/**','**/Binaries/**','**/Saved/**','**/Intermediate/**','**/Source/**','**/Build/**','**/Content/Runtime/**','**/Content/Oboro/**','**/Config/**','**/DerivedDataCache/**']},
    watch:{ignored:['**/.tools/**','**/Art/**','**/Intermediate/**','**/Binaries/**','**/Saved/**','**/Build/**','**/Content/Runtime/**','**/Content/Oboro/**','**/DerivedDataCache/**','**/Showcase/**']}
  }
})
