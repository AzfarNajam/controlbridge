const el = id => document.getElementById(id);
for (const [key, run] of Object.entries(trace)) {
  el(key).textContent = run.ms + ' ms measured';
  el(key+'Log').textContent = run.lines.map((s,i)=>run.decisions[i].toUpperCase()+' '+s).join('\n\n');
}
let active=false, manual=false, start, begin, stop, frame;
const phase=el('phase'), hold=el('hold');
function lock(value){
  active=value;
  el('brief').disabled=phase.disabled=el('pulse').disabled=value;
  hold.disabled=value && !manual;
  hold.classList.toggle('active',value && manual);
}
function idle(){
  cancelAnimationFrame(frame);
  lock(false);
  start=Math.round(Number(phase.value)*1000);
  el('offset').textContent=phase.value+' s';
  el('bar').style.left=el('cursor').style.left=start/40+'%';
  el('bar').style.width='0';
  el('status').textContent='Ready · Lid closed';
  el('immediate').textContent='Event recorder · Ready';
  el('slow').textContent='Polling · Ready';
  el('fast').textContent='Interrupt · Ready';
}
function draw(){
  const now=Math.min(4000,start+performance.now()-begin);
  const end=Math.min(now,stop);
  const open=now<stop;
  const sampled=end>2000 || (open && end===2000);
  const edge=end-start>=30;
  el('cursor').style.left=now/40+'%';
  el('bar').style.width=(end-start)/40+'%';
  el('status').textContent=(open?'Lid open':'Lid closed')+' · '+Math.round(end-start)+' ms';
  el('slow').textContent='Polling · '+(sampled?'Detected':open?'Waiting':'Missed');
  el('fast').textContent='Interrupt · '+(edge?'Detected':open?'Settling':'Missed');
  el('immediate').textContent=open?'Recorder · Opening saved':'Recorder · Both edges saved';
  if(open) frame=requestAnimationFrame(draw);
  else lock(false);
}
function run(byHand,duration=500){
  if(active)return;
  idle();
  manual=byHand;
  begin=performance.now();
  stop=manual?4000:start+duration;
  lock(true);
  draw();
}
function release(){
  if(!active || !manual)return;
  stop=Math.min(4000,start+performance.now()-begin);
  cancelAnimationFrame(frame);
  draw();
}
phase.oninput=idle;
el('brief').onclick=()=>run(false,10);
el('pulse').onclick=()=>run(false);
el('reset').onclick=()=>{phase.value='0.5';idle()};
hold.onpointerdown=e=>{hold.setPointerCapture(e.pointerId);run(true)};
hold.onpointerup=hold.onpointercancel=hold.onlostpointercapture=release;
hold.onkeydown=e=>{if([' ','Enter'].includes(e.key)){e.preventDefault();if(!e.repeat)run(true)}};
hold.onkeyup=e=>{if([' ','Enter'].includes(e.key))release()};
window.addEventListener('blur',release);
idle();
