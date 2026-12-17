/* Sattva Intelligence design system behaviour (prototype). No dependencies. */
(function(){
"use strict";
var root=document.documentElement;

/* Theme: reading (light) is the prototype default; the choice is remembered. */
var themeBtn=document.querySelector("[data-theme-toggle]");
function setTheme(t){
  if(t==="dark")root.dataset.theme="dark";else delete root.dataset.theme;
  try{localStorage.setItem("si-ds-theme",t)}catch(e){}
  if(themeBtn){themeBtn.setAttribute("aria-pressed",t==="dark"?"true":"false");themeBtn.setAttribute("aria-label",t==="dark"?"Switch to reading (light) mode":"Switch to dark mode")}
}
if(themeBtn){setTheme(root.dataset.theme==="dark"?"dark":"light");themeBtn.addEventListener("click",function(){setTheme(root.dataset.theme==="dark"?"light":"dark")})}

/* Disclosure menus: one open at a time, Escape closes, focus returns to the button. */
var tops=[].slice.call(document.querySelectorAll(".nav-top"));
function closeAll(except){tops.forEach(function(b){if(b!==except){b.setAttribute("aria-expanded","false");var m=document.getElementById(b.getAttribute("aria-controls"));if(m)m.classList.remove("open")}})}
tops.forEach(function(b){
  b.addEventListener("click",function(e){
    e.stopPropagation();
    var open=b.getAttribute("aria-expanded")==="true";closeAll(b);
    b.setAttribute("aria-expanded",open?"false":"true");
    document.getElementById(b.getAttribute("aria-controls")).classList.toggle("open",!open);
  });
});
document.addEventListener("click",function(e){if(!e.target.closest(".has-menu"))closeAll()});
document.addEventListener("keydown",function(e){
  if(e.key!=="Escape")return;
  var openBtn=tops.filter(function(b){return b.getAttribute("aria-expanded")==="true"})[0];
  closeAll();if(openBtn)openBtn.focus();
  if(nav&&nav.classList.contains("open")){toggleNav(false);menuBtn.focus()}
});

/* Mobile navigation */
var menuBtn=document.querySelector(".menu-toggle"),nav=document.getElementById("primary-nav");
function toggleNav(open){if(open){var h=document.querySelector(".site-header").getBoundingClientRect();nav.style.top=h.bottom+"px"}nav.classList.toggle("open",open);menuBtn.setAttribute("aria-expanded",open?"true":"false");document.body.style.overflow=open?"hidden":""}
if(menuBtn&&nav)menuBtn.addEventListener("click",function(){toggleNav(!nav.classList.contains("open"))});

/* Click-to-load video: nothing is requested from YouTube until the reader asks. */
[].forEach.call(document.querySelectorAll(".video[data-id]"),function(v){
  var b=v.querySelector("button");if(!b)return;
  b.addEventListener("click",function(){
    var f=document.createElement("iframe");
    f.src="https://www.youtube-nocookie.com/embed/"+encodeURIComponent(v.dataset.id)+"?autoplay=1"+(v.dataset.start?"&start="+v.dataset.start:"");
    f.title=v.dataset.title||"Video";f.allow="autoplay; encrypted-media; picture-in-picture";f.allowFullscreen=true;
    v.innerHTML="";v.appendChild(f);
  });
});

/* Table of contents: mark the section being read. */
var tocLinks=[].slice.call(document.querySelectorAll(".toc a[href^='#']"));
if(tocLinks.length&&"IntersectionObserver" in window){
  var map={};tocLinks.forEach(function(a){map[a.getAttribute("href").slice(1)]=a});
  var io=new IntersectionObserver(function(es){es.forEach(function(en){if(en.isIntersecting){tocLinks.forEach(function(a){a.classList.remove("active")});var a=map[en.target.id];if(a)a.classList.add("active")}})},{rootMargin:"-20% 0px -70% 0px"});
  Object.keys(map).forEach(function(id){var s=document.getElementById(id);if(s)io.observe(s)});
}

/* Verse layers: show or hide each layer; all are visible when printed. */
[].forEach.call(document.querySelectorAll(".layer-tabs button"),function(b){
  b.addEventListener("click",function(){
    var on=b.getAttribute("aria-pressed")!=="true";b.setAttribute("aria-pressed",on?"true":"false");
    var l=document.getElementById(b.getAttribute("aria-controls"));if(l)l.hidden=!on;
  });
});
[].forEach.call(document.querySelectorAll("[data-copy]"),function(b){
  b.addEventListener("click",function(){
    var t=document.getElementById(b.dataset.copy);if(!t||!navigator.clipboard)return;
    navigator.clipboard.writeText(t.innerText.trim()).then(function(){var o=b.textContent;b.textContent="Copied";setTimeout(function(){b.textContent=o},1400)});
  });
});

/* Teaching directory filters */
var fbtns=[].slice.call(document.querySelectorAll(".filters button"));
fbtns.forEach(function(b){
  b.addEventListener("click",function(){
    fbtns.forEach(function(x){x.setAttribute("aria-pressed",x===b?"true":"false")});
    var f=b.dataset.filter;
    [].forEach.call(document.querySelectorAll(".course"),function(c){c.hidden=!(f==="all"||c.dataset.status.split(" ").indexOf(f)>-1)});
    var live=document.getElementById("filter-status");
    if(live)live.textContent=document.querySelectorAll(".course:not([hidden])").length+" engagements shown";
  });
});
})();
