/* Share same-page report reads without modifying the browser's global fetch. */
(function(){
  'use strict';
  function createReportReader(fetcher){
    const pending=new Map();
    return async function read(file){
      if(typeof file!=='string'||!/^[a-z0-9][a-z0-9-]*\.(json|csv)$/.test(file))throw Error('Invalid report name');
      if(!pending.has(file)){
        const request=Promise.resolve().then(()=>fetcher(file,{cache:'no-store'}));
        pending.set(file,request);
        request.then(response=>{if(!response.ok&&pending.get(file)===request)pending.delete(file);},
          ()=>{if(pending.get(file)===request)pending.delete(file);});
      }
      return (await pending.get(file)).clone();
    };
  }
  if(typeof module!=='undefined'&&module.exports)module.exports={createReportReader};
  if(typeof window!=='undefined')window.IPTVReports={fetch:createReportReader(window.fetch.bind(window))};
})();
