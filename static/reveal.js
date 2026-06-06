(function(){
  function onScroll(){
    var items = document.querySelectorAll('.reveal');
    var wh = window.innerHeight || document.documentElement.clientHeight;
    for (var i=0; i<items.length; i++){
      var el = items[i];
      var rect = el.getBoundingClientRect();
      if (rect.top < wh - 60){
        el.classList.add('revealed');
      }
    }
  }
  document.addEventListener('scroll', onScroll, { passive: true });
  document.addEventListener('DOMContentLoaded', onScroll);
  window.addEventListener('load', onScroll);
})();
