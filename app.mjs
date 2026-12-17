import { review } from './policy.mjs';
const versions = [
  { revision: 1, pence: 110000, scope: 'Reception and two meeting rooms' },
  { revision: 2, pence: 125000, scope: 'Reception, two meeting rooms and the stairwell' }
];
const money = n => new Intl.NumberFormat('en-GB',{style:'currency',currency:'GBP'}).format(n/100);
let view, current, opened, submitted, log;
function reset() {
  view='Customer'; current=opened=0; submitted=null; log=['Office issued v1. Customer opened v1.']; render();
}
function render() {
  const office=view==='Office', quote=versions[office?current:opened];
  const result=submitted===null?'Awaiting acceptance':review(versions[current],versions[submitted]);
  document.querySelectorAll('[data-view]').forEach(b=>b.setAttribute('aria-pressed',String(b.dataset.view===view)));
  document.querySelector('#work').innerHTML='<p class="eyebrow">'+view+' copy · Q-104</p><h2>Alder House</h2><dl><div><dt>Quote revision</dt><dd>v'+quote.revision+'</dd></div><div><dt>Agreed scope</dt><dd>'+quote.scope+'</dd></div><div><dt>Total</dt><dd>'+money(quote.pence)+'</dd></div></dl>';
  let guidance;
  if (!current && !office && submitted === opened) guidance = 'The original quote matches. Switch to Office and issue v2 to see why the booking changes.';
  else if (!current) guidance = office ? 'Add the stairwell to issue a revised quote for £1,250.' : 'Start by switching to Office. The customer’s original quote stays open while you change the scope.';
  else if (submitted === current) guidance = 'Ready to book. The customer accepted the revised scope and price. Reset to try again.';
  else if (office && opened === current) guidance = 'Switch to Customer and accept the revised quote to release the booking.';
  else if (office && submitted !== null) guidance = 'The booking is on hold. Switch to Customer, open the latest quote and accept v2.';
  else if (office) guidance = 'Switch to Customer to try accepting the copy they have open.';
  else if (opened < current && submitted === opened) guidance = 'Booking on hold. Open the latest quote and accept the revised price to release the job.';
  else if (opened < current) guidance = 'Try accepting v1. Watch the booking decision when the customer and office have different prices.';
  else guidance = 'Check the revised scope and total, then accept v2 to release the booking.';
  document.querySelector('#guide').textContent = guidance;
  let nextView = null;
  if (office && current && submitted !== current) nextView = 'Customer';
  if (!office && !current) nextView = 'Office';
  document.querySelectorAll('[data-view]').forEach(button => {
    button.classList.toggle('suggested', button.dataset.view === nextView);
  });
  const panel=document.querySelector('#work');
  function action(label,fn,disabled=false) {
    const b=document.createElement('button');b.textContent=label;b.className='primary';b.disabled=disabled;b.onclick=()=>{fn();const heading=panel.querySelector('h2');heading.tabIndex=-1;heading.focus();};panel.append(b);
  }
  if(office) action(current?'Revision v2 issued':'Issue v2 · add stairwell',()=>{current=1;log.push('Office issued v2 with the stairwell added.');render();},!!current);
  else {
    action('Accept v'+quote.revision,()=>{submitted=opened;log.push('Customer accepted v'+quote.revision+'.');render();},submitted===opened);
    if(opened<current) action('Open latest quote',()=>{opened=current;log.push('Customer opened v2.');render();});
  }
  const side=document.querySelector('#aside');
  side.innerHTML='<p class="eyebrow">Office booking decision</p><h2>'+result+'</h2><p class="state '+(result.startsWith('Hold')?'hold':'')+'">'+(submitted===null?'The office needs a matching acceptance.':'Customer accepted v'+versions[submitted].revision+' · Current quote v'+versions[current].revision)+'.</p><h3>Decision history</h3>';
  const list=document.createElement('ol');log.forEach(line=>{const item=document.createElement('li');item.textContent=line;list.append(item);});side.append(list);
  document.querySelector('#feedback').textContent=view+' view. '+result+'.';
}
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>{view=b.dataset.view;render();});
document.querySelector('#reset').onclick=reset;
reset();
