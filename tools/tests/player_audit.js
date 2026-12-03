// Actual placement/right-click/attack packet audit; disposable offline server only.
// Requires minecraft-protocol (install outside repo, set NODE_PATH if needed).
// Usage: node tools/tests/player_audit.js /path/to/player_audit_manifest.json
// auditbot must already be an operator. This destroys test-world custom blocks.
const fs = require('fs');
const mp = require('minecraft-protocol');
const manifest = JSON.parse(fs.readFileSync(process.argv[2], 'utf8'));
const client = mp.createClient({host: process.env.MC_HOST || '127.0.0.1',
  port: Number(process.env.MC_PORT || 25565), username: 'auditbot', auth: 'offline', version: '1.21.11'});
const delay = ms => new Promise(r => setTimeout(r, ms));
let current = {x:298.5,y:2,z:300.5,yaw:-90,pitch:28.4};
let hitboxes = new Map(), messages = [], failures = [], seq = 1;
function message(p) {
  const text = JSON.stringify(p);
  messages.push(text);
  if (text.includes('FAIL_PLAYER_')) { failures.push(text); console.log('SERVER_ASSERTION', text); }
}
client.on('systemChat', message);
client.on('playerChat', message);
client.on('spawn_entity', p => {if (p.type === 69) hitboxes.set(p.entityId,p);});
client.on('chunk_batch_finished', () => client.write('chunk_batch_received', {chunksPerTick:20}));
client.on('entity_destroy', p => {for(const id of p.entityIds) hitboxes.delete(id);});
client.on('position', p => {
  current = {...current, x:p.x,y:p.y,z:p.z,yaw:p.yaw,pitch:p.pitch};
  client.write('teleport_confirm', {teleportId:p.teleportId,x:p.x,y:p.y,z:p.z,yRot:p.yaw,xRot:p.pitch});
});
client.on('error', e => {console.error(e); process.exitCode=1;});
client.on('kick_disconnect', p => {console.error('KICK',p);process.exitCode=1;});
const ticker = setInterval(() => {
  if(client.state === 'play') client.write('look', {yaw:current.yaw,pitch:current.pitch,
    flags:{onGround:true,hasHorizontalCollision:false}});
},500);
async function stage(i,name) {
  const start = messages.length, marker=`PA_DONE ${i} ${name}`;
  client.chat(`/function test:pa_${i}_${name}`);
  const limit = Date.now()+10000;
  while(!messages.slice(start).some(m=>m.includes(marker))) {
    if(Date.now()>limit) throw new Error(`Timeout ${marker}; check operator permissions / loaded fixtures`);
    await delay(25);
  }
}
async function hitbox() {
  const limit = Date.now()+8000;
  while(![...hitboxes.values()].some(h=>Math.abs(h.x-301.5)<.01&&Math.abs(h.z-300.5)<.01) && Date.now()<limit) await delay(50);
  const h=[...hitboxes.values()].find(h=>Math.abs(h.x-301.5)<.01&&Math.abs(h.z-300.5)<.01);
  if(!h)throw new Error('No target interaction after placement');
  return h.entityId;
}
async function place() {
  client.write('block_place',{hand:'main_hand',location:{x:301,y:1,z:300},direction:1,
    cursorX:.5,cursorY:1,cursorZ:.5,insideBlock:false,worldBorderHit:false,sequence:seq++});
  await delay(180);
}
client.once('login', async () => {
  try {
    client.write('player_loaded',{});
    await delay(1200);
    for(const item of manifest) {
      const i=item.index;
      await stage(i,'setup'); await delay(150);
      await place(); await stage(i,'placed');
      const id=await hitbox();
      client.write('use_entity',{target:id,mouse:0,x:0,y:0,z:0,hand:0,sneaking:false});
      await delay(150); await stage(i,'open');
      client.write('use_entity',{target:id,mouse:0,x:0,y:0,z:0,hand:0,sneaking:false});
      await delay(150); await stage(i,'closed');
      client.write('use_entity',{target:id,mouse:1,x:0,y:0,z:0,sneaking:false});
      await delay(150); await stage(i,'broken');
      await place(); await stage(i,'replaced');
      console.log('PLAYER_TYPE_DONE',item.id);
    }
    console.log('PLAYER_AUDIT_DONE',manifest.length,'assertion_failures',failures.length);
    if(failures.length)process.exitCode=1;
  } catch(e) {console.error(e);process.exitCode=1;}
  finally { clearInterval(ticker); client.end(); }
});
setTimeout(()=>{console.error('Overall timeout');process.exit(1);},600000).unref();
