const fs=require('fs'),vm=require('vm'),assert=require('assert/strict');
const html=fs.readFileSync('static/index.html','utf8');
const theme=html.slice(html.indexOf('let ncThemeTouched=false;'),html.indexOf('async function ncRestoreTheme(){'));
const restore=html.match(/async function ncRestoreTheme\(\)\{[\s\S]*?\n\}/)[0];
const save=html.match(/^async function saveNow\(\).*$/m)[0];
let dark=false,stored='dark',calls=[],messages=[];
const nodes={saveNowBtn:{disabled:false},saveCaption:{}};
const ctx={Promise,document:{body:{classList:{contains:()=>dark,toggle:(_,v)=>{dark=v}}}},$:id=>nodes[id],toast:s=>messages.push(s),
 api:async(path,payload)=>{calls.push([path,payload]);if(payload)stored=payload.theme;
 return path==='/api/save_snapshot'?{time:'12:00',folder:'SAVES',filename:'test.zip'}:{theme:stored}}};
vm.createContext(ctx);vm.runInContext(theme+restore+'\n'+save,ctx);
(async()=>{
 await ctx.ncRestoreTheme();assert.equal(dark,true);
 const a=ctx.toggleTheme(),b=ctx.toggleTheme(),c=ctx.saveNow(),d=ctx.toggleTheme();
 await Promise.all([a,b,c,d]);
 assert.equal(stored,'light');
 assert.deepEqual(calls.map(x=>[x[0],x[1]?.theme]),[['/api/theme',undefined],['/api/theme','light'],['/api/theme','dark'],['/api/save_snapshot','dark'],['/api/theme','light']]);
 assert.equal(dark,false);assert.equal(nodes.saveNowBtn.disabled,false);
 assert(messages.some(s=>s.includes('Сохранено')));
 console.log('PASS: theme restore, rapid toggles, manual save ordering');
})().catch(e=>{console.error(e);process.exitCode=1});
