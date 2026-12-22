/* Homepage: open a folded section when a link points into it, and open all of them for printing. */
(function(){
  var folds=[].slice.call(document.querySelectorAll('details.fold'));
  function go(){
    var id=location.hash.slice(1),t=id&&document.getElementById(id),f=t&&t.closest('details.fold');
    if(f){f.open=true;t.scrollIntoView();}
  }
  document.addEventListener('click',function(e){
    var a=e.target.closest&&e.target.closest('a[href^="#"]');
    if(a&&a.getAttribute('href')===location.hash)setTimeout(go,0);
  });
  window.addEventListener('hashchange',go);
  window.addEventListener('beforeprint',function(){folds.forEach(function(f){f.open=true;});});
  go();
})();
