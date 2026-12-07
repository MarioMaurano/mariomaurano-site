// Auto-height for same-origin app iframes
(function(){
  function fit(f){try{var d=f.contentDocument;if(!d||!d.body)return;var h=Math.max(d.body.scrollHeight,d.documentElement.scrollHeight);if(h>100)f.style.height=(h+8)+'px';}catch(e){}}
  document.querySelectorAll('iframe[data-autoh]').forEach(function(f){
    f.addEventListener('load',function(){fit(f);var n=0;var t=setInterval(function(){fit(f);if(++n>20)clearInterval(t);},500);});
  });
})();
