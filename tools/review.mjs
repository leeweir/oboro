import {chromium} from 'playwright-core'
import {existsSync} from 'node:fs'
let chrome='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome'
const browser=await chromium.launch({executablePath:process.env.CHROME|| (existsSync(chrome)?chrome:undefined),headless:true,args:['--enable-unsafe-swiftshader','--use-angle=metal','--disable-background-timer-throttling']})
const page=await browser.newPage({viewport:{width:+process.env.W||1440,height:+process.env.H||900},deviceScaleFactor:1})
page.on('console',msg=>console.log(msg.type(),msg.text().slice(-1200)))
page.on('pageerror',e=>console.log(e))
try{
  await page.goto(process.env.GAME_URL||'http://127.0.0.1:5173/?quick')
  await page.waitForSelector('#loading',{state:'detached',timeout:30000})
  await page.waitForTimeout(1100)
  const save=async name=>page.screenshot({path:'.tools/'+name+'.jpg',quality:94})
  await save('arena')
  if(process.env.COMBAT){
    await page.keyboard.down('KeyW');await page.waitForTimeout(780);await page.keyboard.up('KeyW')
    await save('close')
    await page.keyboard.down('KeyJ');await page.waitForTimeout(1030)
    await save('slash')
    await page.keyboard.up('KeyJ');await page.keyboard.press('Escape');await page.waitForTimeout(400)
    await save('menu')
  }
} finally{await browser.close()}
