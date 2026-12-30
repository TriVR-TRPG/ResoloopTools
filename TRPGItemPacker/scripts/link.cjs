// ResoLoop handles the manifest. Use one ResoniteLink session for reflection,
// batch creation with forward references, and readback of the generated item.
const {once} = require('node:events');

async function connect(url) {
  const socket = new WebSocket(url);
  const pending = new Map();
  let sequence = 0;
  function abort(error) {
    for (const {reject} of pending.values()) reject(error);
    pending.clear();
    socket.close();
  }
  socket.onclose = () => abort(Error('ResoniteLink disconnected'));
  socket.onmessage = ({data}) => {
    try {
      const reply = JSON.parse(data);
      const call = pending.get(reply.sourceMessageId);
      if (!call) throw Error(reply.errorInfo || 'Unexpected ResoniteLink reply');
      pending.delete(reply.sourceMessageId);
      if (reply.success) call.resolve(reply);
      else call.reject(Error(call.label + ': ' + reply.errorInfo));
    } catch (e) { abort(e); }
  };
  try { await once(socket,'open',{signal:AbortSignal.timeout(10000)}); }
  catch (e) { socket.close(); throw e; }
  function request($type, body) {
    const messageId = String(++sequence);
    const label = [$type,body.componentType || body.syncObjectType || body.slotId].join(' ');
    const timer = setTimeout(()=>abort(Error('Timeout: '+label)),60000);
    return new Promise((resolve,reject)=>{
      pending.set(messageId,{resolve,reject,label});
      socket.send(JSON.stringify({$type,messageId,...body}));
    }).finally(()=>{ clearTimeout(timer); pending.delete(messageId); });
  }
  return {
    close:()=>socket.close(),
    async get(slotId,depth=0,includeComponentData=false) {
      return (await request('getSlot',{slotId,depth,includeComponentData})).data;
    },
    async definitions(types) {
      const definitions = new Map();
      const nested = new Set();
      function collect(member) {
        if (member.$type==='list') collect(member.elementDefinition);
        if (member.$type==='syncObject') nested.add(member.type.type);
      }
      async function describe(type,sync=false) {
        const reply = sync ? await request('getSyncObjectDefinition',{syncObjectType:type,flattened:true})
          : await request('getComponentDefinition',{componentType:type,flattened:true});
        definitions.set(type,reply.definition.members);
        Object.values(reply.definition.members).forEach(collect);
      }
      for (let i=0;i<types.length;i+=12) await Promise.all(types.slice(i,i+12).map(t=>describe(t)));
      for (const type of nested) await describe(type,true);
      return definitions;
    },
    async batch(operations) {
      const {responses} = await request('dataModelOperationBatch',{operations});
      if (responses.length!==operations.length) throw Error('Incomplete ResoniteLink batch');
      const errors = responses.flatMap((reply,i)=>{
        const {data} = operations[i];
        return reply.success ? [] : [(data.componentType || data.name?.value || data.id)+' '+reply.errorInfo];
      });
      if (errors.length) throw Error(errors.length+' errors\n'+errors.slice(0,4).join('\n'));
    }
  };
}
module.exports = {connect};
