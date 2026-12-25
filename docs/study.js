const ms = us => (us/1000).toFixed(3);
const trials = captures.timed.map(line => {
  const [,id,target,width,read,hit] = line.split(' ').map(Number);
  return {id,target,width,read,hit,line};
});
const after = recordedPairs.map((line,i)=>{
  const [,id,target,down,up,check,hit] = line.split(' ').map(Number);
  if(id!==trials[i].id || target!==trials[i].target || !(up>down && check>down))
    throw Error('Unmatched capture');
  return {line,width:up-down,read:check-down,hit};
});
const count = rows => rows.filter(t=>t.hit).length;
el('oldTotal').textContent=count(trials)+' / '+trials.length;
el('newTotal').textContent=after.length+' / '+trials.length;
el('confirmed').textContent=count(after);
let selected;
function inspect(){
  const index = Number(el('trial').value);
  const t = selected[index-1], a = after[t.id-1];
  el('number').textContent = index;
  function show(node,title,event){
    const label=document.createElement('b');
    label.textContent=title;
    el(node).replaceChildren(label,'Open '+ms(event.width)+' ms',document.createElement('br'),'Check '+ms(event.read)+' ms');
  }
  show('width', t.hit?'Before · Reported':'Before · Missed', t);
  show('read', a.hit?'After · Saved + confirmed':'After · Saved only', a);
  el('signal').style.width = a.width/1100+'%';
  el('check').style.left = a.read/1100+'%';
  el('verdict').textContent = a.hit ?
    'Both edges saved. The signal stayed active for another '+ms(a.width-a.read)+' ms after the check.' :
    'Both edges saved. The signal ended '+ms(a.read-a.width)+' ms before the check, so the lid was already closed.';
  el('raw').textContent = t.line+'\n'+a.line;
}
for(const target of [10,20,30,50,100]){
  const group = trials.filter(t=>t.target===target);
  const paired = group.map(t=>after[t.id-1]);
  const row = el('results').insertRow();
  const btn = document.createElement('button');
  btn.textContent = target+' ms';
  row.insertCell().append(btn);
  for(const n of [count(group),paired.length,count(paired)]){
    const score=row.insertCell();
    score.textContent=n+' / '+group.length;
    score.className=n?'hit':'miss';
  }
  btn.onclick = ()=>{
    for(const r of el('results').rows){
      r.classList.toggle('selected',r===row);
      r.querySelector('button').setAttribute('aria-pressed',String(r===row));
    }
    selected = group;
    inspect();
  };
}
el('trial').oninput = inspect;
el('results').rows[2].querySelector('button').click();
for(const [target,line] of captures.button){
  const [,id,width,read,hit] = line.split(' ').map(Number);
  const row = el('clicks').insertRow();
  for(const value of [target+' ms',ms(width)+' ms',hit?'Yes':'No']) row.insertCell().textContent=value;
}
el('allLines').textContent = captures.timed.concat(recordedPairs).join('\n');
