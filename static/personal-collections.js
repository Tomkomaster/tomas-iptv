/* Versioned, device-local preferences. No playlist or stream data is stored. */
(function(){
  'use strict';
  const STORAGE_KEY='tomas-iptv.personal-collections.v1';
  const blank=()=>({version:1,nextId:1,favourites:[],collections:[]});
  const validKey=k=>typeof k==='string'&&k.length>0&&k.length<=1024;
  const validName=n=>typeof n==='string'&&n===n.trim()&&n.length>0&&n.length<=60;
  const normalize=n=>n.trim().normalize('NFKC').toLowerCase();
  const validKeys=a=>Array.isArray(a)&&a.every(validKey)&&new Set(a).size===a.length;
  function validate(s){
    if(!s||s.version!==1||!Number.isSafeInteger(s.nextId)||s.nextId<1||!validKeys(s.favourites)||!Array.isArray(s.collections))throw Error('Unsupported or invalid personal data');
    const ids=new Set(),names=new Set();
    for(const c of s.collections){
      if(!c||!Number.isSafeInteger(c.id)||c.id<1||c.id>=s.nextId||ids.has(c.id)||!validName(c.name)||names.has(normalize(c.name))||!validKeys(c.keys))throw Error('Invalid collection');
      ids.add(c.id);names.add(normalize(c.name));
    }
    return s;
  }
  function parse(raw){return raw===null?blank():validate(JSON.parse(raw));}
  function load(storage){return parse(storage.getItem(STORAGE_KEY));}
  function save(storage,state){validate(state);storage.setItem(STORAGE_KEY,JSON.stringify(state));}
  function toggle(keys,key){if(!validKey(key))throw Error('Invalid channel key');return keys.includes(key)?keys.filter(k=>k!==key):[...keys,key];}
  function renameValue(state,name,except){
    const value=typeof name==='string'?name.trim():'';
    if(!validName(value))throw Error('Collection name must contain 1–60 characters.');
    if(state.collections.some(c=>c.id!==except&&normalize(c.name)===normalize(value)))throw Error('A collection with this name already exists.');
    return value;
  }
  function update(state,action){
    validate(state);
    const id=action.id;
    const existing=state.collections.find(c=>c.id===id);
    switch(action.type){
      case 'favourite':return {...state,favourites:toggle(state.favourites,action.key)};
      case 'create':{
        const name=renameValue(state,action.name);
        if(state.nextId>=Number.MAX_SAFE_INTEGER)throw Error('Collection ID limit reached.');
        return {...state,nextId:state.nextId+1,collections:[...state.collections,{id:state.nextId,name,keys:[]}]};
      }
      case 'rename':{
        if(!existing)throw Error('Collection no longer exists.');
        const name=renameValue(state,action.name,id);
        return {...state,collections:state.collections.map(c=>c.id===id?{...c,name}:c)};
      }
      case 'delete':
        if(!existing)throw Error('Collection no longer exists.');
        return {...state,collections:state.collections.filter(c=>c.id!==id)};
      case 'member':
        if(!existing)throw Error('Collection no longer exists.');
        return {...state,collections:state.collections.map(c=>c.id===id?{...c,keys:toggle(c.keys,action.key)}:c)};
      default:throw Error('Unknown preference operation.');
    }
  }
  function membership(state,view){
    if(view==='favourites')return new Set(state.favourites);
    if(view.startsWith('collection:')){
      const c=state.collections.find(c=>'collection:'+c.id===view);
      return new Set(c?.keys||[]);
    }
    return null;
  }
  function counts(keys,available){
    const present=keys.filter(k=>available.has(k)).length;
    return {present,missing:keys.length-present,total:keys.length};
  }
  // Backups contain preferences only, never provider addresses or credentials.
  const MAX_BACKUP_BYTES=2*1024*1024;
  function backup(state){
    validate(state);
    const clean={version:1,nextId:state.nextId,favourites:[...state.favourites],
      collections:state.collections.map(c=>({id:c.id,name:c.name,keys:[...c.keys]}))};
    return JSON.stringify({format:'tomas-iptv-collections',version:1,preferences:clean},null,2)+'\n';
  }
  function importBackup(raw){
    if(typeof raw!=='string'||raw.length>MAX_BACKUP_BYTES)throw Error('Backup exceeds the size limit.');
    const doc=JSON.parse(raw);
    if(!doc||doc.format!=='tomas-iptv-collections'||doc.version!==1)throw Error('Unsupported collection backup format.');
    validate(doc.preferences);
    const s=doc.preferences;
    return {version:1,nextId:s.nextId,favourites:[...s.favourites],
      collections:s.collections.map(c=>({id:c.id,name:c.name,keys:[...c.keys]}))};
  }
  const api={STORAGE_KEY,blank,parse,load,save,update,membership,counts,backup,importBackup,MAX_BACKUP_BYTES};
  if(typeof module!=='undefined'&&module.exports)module.exports=api;
  if(typeof window!=='undefined')window.IPTVCollections=api;
})();
