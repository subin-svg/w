(() => {
  'use strict';
  const config = JSON.parse(document.getElementById('payment-config').textContent);
  const $ = (s) => document.querySelector(s), $$ = (s) => [...document.querySelectorAll(s)];
  const storageKey = 'linkticket.payment.demo.v2';
  const defaultState = () => ({date:Object.keys(config.dates)[0], grade:'VIP', seats:['7-12','7-13'], discount:'none'});
  const dates = config.dates;
  const isAvailable = (row,col) => row > 1 && row < 9 && !(row === 7 && col >= 9 && col <= 11);
  let state = defaultState();
  try { const saved = JSON.parse(sessionStorage.getItem(storageKey));
    if (saved && dates[saved.date] && Object.hasOwn(config.prices,saved.grade) && ['none','youth','coupon'].includes(saved.discount) && Array.isArray(saved.seats)) {
      state = {...saved, seats:[...new Set(saved.seats)].filter(id => {if(typeof id !== 'string' || !/^\d{1,2}-\d{1,2}$/.test(id)) return false; const [r,c]=id.split('-').map(Number);return r>=1&&r<=10&&c>=1&&c<=16&&isAvailable(r,c);}).slice(0,config.maxSeats)};
    }
  } catch (_) { /* Private browsing or stale demo data: use defaults. */ }
  const money = n => n.toLocaleString('ko-KR')+'원';
  let toastTimer;
  function toast(text) {const el=$('.lt-toast');el.textContent=text;el.classList.add('visible');clearTimeout(toastTimer);toastTimer=setTimeout(()=>el.classList.remove('visible'),3500);}
  function modal(title,text) {$('#dialog-title').textContent=title;$('#dialog-text').textContent=text;$('.lt-dialog').showModal();}
  function save(){try{sessionStorage.setItem(storageKey,JSON.stringify(state));}catch(_){toast('브라우저 저장이 제한되어 페이지 이동 시 선택 정보가 초기화될 수 있습니다.');}}
  function totals(){const subtotal=state.seats.length*config.prices[state.grade];const discount=state.discount==='youth'?Math.floor(subtotal*.2):state.discount==='coupon'?Math.min(subtotal,10000):0;const fee=state.seats.length*config.fee;return {subtotal,discount,fee,total:subtotal-discount+fee};}
  function render(){
    const t=totals();
    for(const [attr,value] of Object.entries({'subtotal':t.subtotal,'discount-total':t.discount,'fee':t.fee,'total':t.total})) $$('[data-'+attr+']').forEach(el=>el.textContent=(attr==='discount-total'&&value?'-':'')+money(value));
    $$('[data-date-summary]').forEach(el=>el.textContent=dates[state.date]);
    $$('[data-date]').forEach(el=>{const active=el.dataset.date===state.date;el.classList.toggle('active',active);el.setAttribute('aria-pressed',String(active));});
    $$('[data-grade]').forEach(el=>{const active=el.dataset.grade===state.grade;el.classList.toggle('active',active);el.setAttribute('aria-pressed',String(active));});
    $$('[data-discount]').forEach(el=>el.value=state.discount);
    $$('[data-seat]').forEach(el=>{const selected=state.seats.includes(el.dataset.seat);el.classList.toggle('selected',selected);el.setAttribute('aria-pressed',String(selected));});
    if($('[data-quantity]')) $('[data-quantity]').textContent=state.seats.length+'매';
    if($('[data-seat-summary]')) $('[data-seat-summary]').textContent=state.seats.length?state.seats.map(id=>{const [r,c]=id.split('-');return `1층 D구역 ${r}열 ${c}번`;}).join(', '):'선택한 좌석 없음';
    const container=$('[data-selected-seats]');
    if(container){container.replaceChildren();if(!state.seats.length){const p=document.createElement('p');p.textContent='좌석을 선택해주세요.';container.append(p);}state.seats.forEach(id=>{const [r,c]=id.split('-');const item=document.createElement('div');item.className='lt-seat-item';const dot=document.createElement('i');dot.textContent='●';const label=document.createElement('span');label.textContent=`1층 D구역 ${r}열 ${c}번`;const price=document.createElement('small');price.textContent=`${state.grade}석  ${money(config.prices[state.grade])}`;label.append(price);const remove=document.createElement('button');remove.textContent='×';remove.setAttribute('aria-label',`${r}열 ${c}번 선택 해제`);remove.addEventListener('click',()=>{state.seats=state.seats.filter(s=>s!==id);save();render();});item.append(dot,label,remove);container.append(item);});}
  }
  $$('[data-money]').forEach(el=>el.textContent=money(Number(el.dataset.money)));
  const grid=$('.lt-seat-grid');
  if(grid) for(let r=1;r<=10;r++) for(let c=1;c<=16;c++){const seat=document.createElement('button');seat.className='lt-seat';seat.dataset.seat=`${r}-${c}`;seat.disabled=!isAvailable(r,c);if(r===7&&c>=9&&c<=11)seat.classList.add('reserved');seat.setAttribute('aria-label',`1층 D구역 ${r}열 ${c}번${seat.disabled?' 선택 불가':''}`);seat.title=seat.getAttribute('aria-label');seat.addEventListener('click',()=>{const id=seat.dataset.seat;if(state.seats.includes(id))state.seats=state.seats.filter(s=>s!==id);else if(state.seats.length<config.maxSeats)state.seats.push(id);else return toast('최대 4매까지 선택할 수 있습니다.');save();render();});grid.append(seat);}
  $$('[data-date]').forEach(el=>el.addEventListener('click',()=>{if(state.date!==el.dataset.date){state.date=el.dataset.date;state.seats=[];toast('관람일이 변경되었습니다. 좌석을 다시 선택해주세요.');save();render();}}));
  $$('[data-grade]').forEach(el=>el.addEventListener('click',()=>{if(state.grade!==el.dataset.grade){state.grade=el.dataset.grade;state.seats=[];toast('등급별 가상 좌석도입니다. 좌석을 다시 선택해주세요.');save();render();}}));
  $$('[data-discount]').forEach(el=>el.addEventListener('change',()=>{state.discount=el.value;save();render();}));
  $('[data-reset]')?.addEventListener('click',()=>{state.seats=[];save();render();});
  $('[data-next]')?.addEventListener('click',e=>{if(!state.seats.length){e.preventDefault();toast('좌석을 1개 이상 선택해주세요.');}else save();});
  $$('[data-demo]').forEach(el=>el.addEventListener('click',()=>toast('이 메뉴는 다른 담당자의 화면 통합 후 연결됩니다.')));
  $$('[data-like]').forEach(el=>el.addEventListener('click',()=>{const pressed=el.getAttribute('aria-pressed')==='true';el.setAttribute('aria-pressed',String(!pressed));el.textContent=pressed?'♡ 찜하기':'♥ 찜 완료';toast(pressed?'찜을 해제했습니다.':'찜 목록에 담았습니다. (현재 화면 데모)');}));
  $$('[data-share]').forEach(el=>el.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(location.href);toast('현재 페이지 주소를 복사했습니다.');}catch(_){modal('공유하기',location.href);}}));
  $('[data-map]')?.addEventListener('click',()=>modal('공연장 안내','KSPO DOME (올림픽체조경기장)\n지도 서비스는 추후 연결됩니다.'));
  $('[data-seat-help]')?.addEventListener('click',()=>modal('좌석 선택 안내','초록색 좌석을 누르면 선택됩니다. 파란색 좌석을 다시 누르면 해제됩니다. 최대 4매까지 선택할 수 있습니다.\n잔여 수량과 좌석 배치는 임시 데이터입니다. 실제 좌석을 확보하지 않습니다.'));
  let zoom=1;$$('[data-zoom]').forEach(el=>el.addEventListener('click',()=>{zoom=el.dataset.zoom==='reset'?1:Math.min(1.5,Math.max(.8,zoom+(el.dataset.zoom==='in'?.1:-.1)));grid.style.transform=`scale(${zoom})`;}));
  let method='';
  $$('[data-method]').forEach(el=>el.addEventListener('click',()=>{method=el.dataset.method;$$('[data-method]').forEach(b=>{b.classList.toggle('active',b===el);b.setAttribute('aria-pressed',String(b===el));});$('[data-card-panel]').hidden=method!=='신용카드';$('.lt-alt-method').hidden=method==='신용카드';$('[data-method-title]').textContent=method+' · 모의 결제';}));
  const required=$$('[data-required]');
  $('[data-all]')?.addEventListener('change',e=>required.forEach(el=>el.checked=e.target.checked));
  required.forEach(el=>el.addEventListener('change',()=>{const count=required.filter(c=>c.checked).length;$('[data-all]').checked=count===required.length;$('[data-all]').indeterminate=count>0&&count<required.length;}));
  $$('[data-terms]').forEach(el=>el.addEventListener('click',()=>modal(el.dataset.terms,'프론트엔드 확인용 약관 예시입니다.\n실제 결제, 개인정보 수집 또는 제3자 제공은 진행되지 않습니다. 실제 서비스 연동 시 확정된 약관 원문과 버전을 연결해야 합니다.')));
  function submitMockPayment(event) {
    const error = $('.lt-form-error');
    const form = $('#lt-mock-payment');
    const fail = message => { event.preventDefault(); error.textContent=message; };
    if (!state.seats.length) return fail('이전 단계에서 좌석을 선택해주세요.');
    if (!method) return fail('결제수단을 선택해주세요.');
    if (!required.every(el=>el.checked)) return fail('필수 약관에 모두 동의해주세요.');
    // Populate a normal HTML form. Django owns success/failure navigation.
    const values = {
      date:state.date, grade:state.grade, discount:state.discount,
      seats:JSON.stringify(state.seats), method,
      card:$('input[name="card"]:checked')?.value || '',
      installment:$('[data-installment]').value,
      terms_finance:required[0].checked?'on':'',
      terms_privacy:required[1].checked?'on':'',
      terms_provider:required[2].checked?'on':''
    };
    Object.entries(values).forEach(([name,value])=>{
      let input=form.querySelector(`input[name="${name}"]`);
      if(!input){input=document.createElement('input');input.type='hidden';input.name=name;form.append(input);}
      input.value=value;
    });
    save();
  }
  $('#lt-mock-payment')?.addEventListener('submit',submitMockPayment);
  $$('[data-complete-info]').forEach(el=>el.addEventListener('click',()=>modal(el.dataset.title,el.dataset.completeInfo)));
  $('[data-close]').addEventListener('click',()=>$('.lt-dialog').close());
  render();
})();
