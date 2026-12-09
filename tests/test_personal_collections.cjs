const test=require('node:test');
const assert=require('node:assert/strict');
const {blank,parse,load,save,update,membership,counts,STORAGE_KEY}=require('../static/personal-collections.js');
const key='SK:canonical:joj';
test('favourites toggle by exact logical key',()=>{
 const state=update(blank(),{type:'favourite',key});
 assert.equal(membership(state,'favourites').has(key),true);
 assert.equal(membership(state,'favourites').has('HU:canonical:joj'),false);
 assert.deepEqual(update(state,{type:'favourite',key}).favourites,[]);
});
test('collections allow overlapping memberships, rename and independent delete',()=>{
 let s=update(blank(),{type:'create',name:' Sports '});
 s=update(s,{type:'create',name:'Family'});
 s=update(s,{type:'member',id:1,key});
 s=update(s,{type:'member',id:2,key});
 s=update(s,{type:'favourite',key});
 s=update(s,{type:'rename',id:1,name:'News'});
 assert.equal(s.collections[0].name,'News');
 assert.equal(membership(s,'collection:1').has(key),true);
 s=update(s,{type:'delete',id:1});
 assert.equal(membership(s,'collection:2').has(key),true);
 assert.equal(s.favourites[0],key);
 assert.equal(s.nextId,3);
});
test('duplicate, empty and oversized names rejected',()=>{
 const s=update(blank(),{type:'create',name:'Sports'});
 for(const name of [' sports ','','x'.repeat(61)])assert.throws(()=>update(s,{type:'create',name}));
});
test('storage round trip and corrupted data are not silently replaced',()=>{
 const data=new Map();
 const storage={getItem:k=>data.get(k)??null,setItem:(k,v)=>data.set(k,v)};
 const state=update(load(storage),{type:'favourite',key});
 save(storage,state);
 assert.deepEqual(load(storage),state);
 data.set(STORAGE_KEY,'{broken');
 assert.throws(()=>load(storage));
 assert.equal(data.get(STORAGE_KEY),'{broken');
 assert.throws(()=>parse(JSON.stringify({...blank(),version:2})));
});
test('missing channels remain saved and counted',()=>{
 const s=update(blank(),{type:'favourite',key});
 assert.deepEqual(counts(s.favourites,new Set()),{present:0,missing:1,total:1});
 assert.equal(membership(s,'favourites').has(key),true);
});
test('failed storage write is surfaced',()=>{
 assert.throws(()=>save({setItem(){throw Error('quota');}},blank()),/quota/);
});

test('portable backup round trip retains absent channels and overlapping memberships',()=>{
 const {backup,importBackup}=require('../static/personal-collections.js');
 let s=update(blank(),{type:'create',name:'Sports'});
 s=update(s,{type:'favourite',key});
 s=update(s,{type:'member',id:1,key});
 assert.deepEqual(importBackup(backup(s)),s);
});
test('backup strips unrelated properties and rejects malformed or newer data',()=>{
 const {backup,importBackup,MAX_BACKUP_BYTES}=require('../static/personal-collections.js');
 const s={...blank(),unrelated:'not exported'};
 assert.deepEqual(importBackup(backup(s)),blank());
 assert.throws(()=>importBackup('{bad'));
 assert.throws(()=>importBackup(JSON.stringify({format:'tomas-iptv-collections',version:2,preferences:blank()})));
 assert.throws(()=>importBackup(JSON.stringify({format:'tomas-iptv-collections',version:1,preferences:{...blank(),favourites:[key,key]}})));
 assert.throws(()=>importBackup('x'.repeat(MAX_BACKUP_BYTES+1)));
});
