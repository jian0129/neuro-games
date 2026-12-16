/* 서비스 워커 등록 + 새 버전 알림 (세 페이지 공통) */
(function(){
 if(!('serviceWorker' in navigator))return;
 addEventListener('load',()=>{
  navigator.serviceWorker.register('./sw_v2.js').then(reg=>{
   const notify=w=>{
    if(document.querySelector('.upd'))return;
    const d=document.createElement('div');d.className='upd';d.setAttribute('role','status');
    d.style.cssText='position:fixed;left:50%;bottom:16px;transform:translateX(-50%);background:#3D2F5C;color:#fff;border-radius:18px;padding:10px 12px 10px 18px;display:flex;align-items:center;gap:12px;box-shadow:0 8px 24px rgba(61,47,92,.3);z-index:99;font:15px/1.4 "Gowun Dodum",sans-serif';
    d.innerHTML='새 버전이 있어요<button style="border:0;border-radius:12px;background:#FFD966;color:#3D2F5C;font:17px Jua,sans-serif;padding:6px 14px;min-height:40px;cursor:pointer">업데이트</button>';
    d.querySelector('button').onclick=()=>{w.postMessage('skip');};
    document.body.appendChild(d);
   };
   if(reg.waiting&&navigator.serviceWorker.controller)notify(reg.waiting);
   reg.addEventListener('updatefound',()=>{const w=reg.installing;if(!w)return;w.addEventListener('statechange',()=>{if(w.state==='installed'&&navigator.serviceWorker.controller)notify(w)})});
  }).catch(()=>{});
  /* 첫 설치 때는 새로고침하지 않고, 이미 쓰던 버전이 바뀔 때만 새로고침 */
  let reloaded=false;const hadCtrl=!!navigator.serviceWorker.controller;
  navigator.serviceWorker.addEventListener('controllerchange',()=>{if(reloaded||!hadCtrl)return;reloaded=true;location.reload()});
 });
})();
