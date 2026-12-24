---
layout: post
title: "NVMe 自問自答題庫 · Identify：認識 controller 和 namespace"
date: 2026-10-01 00:00:00 +0800
categories: [nvme]
permalink: /nvme/question-bank/identify/zh-tw/
lang: zh-TW
detail: /DOCS/nvme-question-bank/identify.html
nvme_quickref: true
nvme_qa: true
spec_teaching: true
last_modified_at: 2026-12-20
---

<div class="nvme-quickref nvme-qa spec-teaching qv" data-spec-series="nvme">
<nav class="qv-top" aria-label="題庫與版本"><a href="/nvme/question-bank/zh-tw/">題庫總索引</a><a href="/DOCS/nvme-question-bank/identify.html">詳細版（圖表和解說）</a><a href="/nvme/question-bank/identify/en/">English</a></nav>
<main id="content">
<div class="st-specs" aria-label="Specification editions"><span>NVM Express Base 2.4</span><span>NVM Command Set 1.3</span><span>NVMe over PCIe Transport 1.4</span></div>
<header><p class="qv-edition">NVMe 自問自答題庫 · 重點版</p><p class="qv-intro">暫存器只能說明最基本的能力，其他資料要靠 Identify 命令查詢。這一冊先講怎麼選對要查的資料、怎麼看懂常用欄位，再講 namespace 的清單為什麼有好幾種。後半談三個實際會遇到的問題：宣告支援和實際行為不同怎麼看、namespace 變動後要重查什麼、更新韌體後哪些資料會變。</p><p class="qv-note">undefined 表示規格沒有規定結果。頁碼是文件上印的頁碼，Base 2.4 的 PDF 頁碼要再加 26。</p></header>
<nav class="qv-list" id="question-index" aria-label="本冊題目"><ol>
<li><a href="#q-044"><span class="qv-number">Q44</span>一個 Identify 命令，怎麼查到這麼多種資料？</a></li>
<li><a href="#q-049"><span class="qv-number">Q49</span>Identify Controller 的識別資訊和能力欄位怎麼看？</a></li>
<li><a href="#q-339"><span class="qv-number">Q339</span>怎麼知道 namespace 支援哪些 LBA 格式、現在用哪一種？</a></li>
<li><a href="#q-045"><span class="qv-number">Q45</span>Active 和 Allocated 的 namespace 清單差在哪裡？</a></li>
<li><a href="#q-340"><span class="qv-number">Q340</span>UUID、NGUID、EUI64 和 NSID，認碟要用哪一個？</a></li>
<li><a href="#q-050"><span class="qv-number">Q50</span>Identify 說支援，實際卻失敗，是誰錯了？</a></li>
<li><a href="#q-051"><span class="qv-number">Q51</span>namespace 變動之後，要重新查哪些資料？</a></li>
<li><a href="#q-052"><span class="qv-number">Q52</span>更新韌體或重設之後，哪些 Identify 資料會改變？</a></li>
</ol></nav>
<article class="qv-question" id="q-044" data-question="44" data-merged="46 47 48"><span class="qv-anchor" id="q-046"></span><span class="qv-anchor" id="q-047"></span><span class="qv-anchor" id="q-048"></span><h2><span class="qv-number">Q44 · Q46 · Q47 · Q48</span>一個 Identify 命令，怎麼查到這麼多種資料？</h2>
<h3>答案</h3><p>靠 CNS 欄位選擇。不同的 CNS 值回傳不同的資料，例如 controller 的能力、某個 namespace 的屬性，或 namespace 的清單。</p>
<h3>原因</h3><p>這些資料描述的對象不同，所以有的 CNS 還要搭配 NSID 指定 namespace，有的要搭配 CSI 指定命令集。</p>
<h3>容易搞混</h3><p>不支援的 CNS 會得到 Invalid Field in Command。namespace 的命令集不支援那個 CNS，則是 Invalid I/O Command Set。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b336">Figure 336</a>（338–339 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b333">Figure 333–334</a>（337 頁）、Figure 337（340 頁）、§5.2.14（337 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-044">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-049" data-question="49" data-merged=""><h2><span class="qv-number">Q49</span>Identify Controller 的識別資訊和能力欄位怎麼看？</h2>
<h3>答案</h3><p>識別資訊回答「這是誰」：SN 是序號，MN 是型號，FR 是目前執行中的韌體版本。能力欄位回答「能做什麼」：OACS 和 ONCS 列出選配的命令，MDTS 限制一筆命令最多傳多少資料。</p>
<h3>原因</h3><p>很多功能是選配的，Host 要先看這些欄位，才知道哪些命令可以送。</p>
<h3>容易搞混</h3><p>MDTS 填 0 是沒有上限，不是不能傳資料。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（340 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（342 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（352–353 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（370–371 頁）、§4.7.1（174 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-049">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-339" data-question="339" data-merged=""><h2><span class="qv-number">Q339</span>怎麼知道 namespace 支援哪些 LBA 格式、現在用哪一種？</h2>
<h3>答案</h3><p>查 Identify Namespace。裡面有一張格式清單，每一項寫著 LBA 有多大、附帶多少 metadata、效能相對如何；FLBAS 指出目前用的是哪一項。</p>
<h3>原因</h3><p>清單只說可以選什麼。要換成別的格式，得執行 Format，原來的資料也會跟著消失。</p>
<h3>容易搞混</h3><p>清單裡 LBA 大小填 0 的項目，表示支援但目前不能用。</p>
<p class="qv-source">答案來自：NVM Command Set 1.3 <a href="/nvme/figure-reference/identify/zh-tw/#figure-n123">Figure 123</a>（86 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-n125">Figure 125</a>（94 頁）、Figure 192（161 頁）、Figure 193（162 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-339">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-045" data-question="45" data-merged=""><h2><span class="qv-number">Q45</span>Active 和 Allocated 的 namespace 清單差在哪裡？</h2>
<h3>答案</h3><p>Active 清單列出接到這個 controller、可以直接使用的 namespace。Allocated 清單列出整個 NVM subsystem 裡存在的 namespace，包括沒有接到這裡的。</p>
<h3>原因</h3><p>namespace 的存在和連接是兩件事：先建立，再接到 controller。管理空間時要看全部，讀寫資料時只看接上的。</p>
<h3>容易搞混</h3><p>NSID 是編號，不是身分。要確認是不是同一個 namespace，要看它的識別碼（EUI64、NGUID 或 UUID）。</p>
<p class="qv-source">答案來自：Base 2.4 §5.2.14.2.2（387 頁）、§5.2.14.2.9（395 頁）、Figure 65–66（79 頁）、§5.2.14.2.3（387 頁）、§4.7.1（174–175 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-045">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-340" data-question="340" data-merged=""><h2><span class="qv-number">Q340</span>UUID、NGUID、EUI64 和 NSID，認碟要用哪一個？</h2>
<h3>答案</h3><p>用 UUID、NGUID 或 EUI64，不要用 NSID。前三種在全世界都不重複，而且在 namespace 存在期間不會改變。</p>
<h3>原因</h3><p>NSID 只是編號。namespace 刪除之後，同一個編號可以給新的 namespace 使用，裡面已經是不同的資料。</p>
<h3>容易搞混</h3><p>controller 至少要提供三種裡的一種，但不一定三種都有，所以要先看它回報了哪些。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b342">Figure 342</a>（387–388 頁）、§5.2.14.2.3（387 頁）、§4.7.1（174–175 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-340">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-050" data-question="50" data-merged="53 297 298"><span class="qv-anchor" id="q-053"></span><h2><span class="qv-number">Q50 · Q53 · Q297 · Q298</span>Identify 說支援，實際卻失敗，是誰錯了？</h2>
<h3>答案</h3><p>不一定有誰錯。「支援」只表示 controller 認得並能處理這個命令，這一次能不能成功，還要看欄位、namespace 的狀態和其他條件。</p>
<h3>原因</h3><p>先看 Status：Invalid Command Opcode 才和「支援」矛盾。其他 Status 說的是這一次為什麼沒做成，要照它的意思找原因。</p>
<h3>容易搞混</h3><p>要確認個別命令，看 Commands Supported and Effects log。它逐一列出每個 Opcode 支不支援，還有執行後可能改變什麼。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（228–229 頁）、§5.2.13.1.6（227 頁）、<a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（352–353 頁）、<a href="/nvme/figure-reference/command/zh-tw/#figure-b103">Figure 103</a>（147 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-050">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-051" data-question="51" data-merged="304"><h2><span class="qv-number">Q51 · Q304</span>namespace 變動之後，要重新查哪些資料？</h2>
<h3>答案</h3><p>看改變的是什麼。接上或移除，影響 Active 清單；建立或刪除，影響 Allocated 清單；重新格式化，改變那個 namespace 自己的屬性。</p>
<h3>原因</h3><p>Host 先前查到的只是當時的內容，不會自動更新。controller 可以用非同步事件提醒，再用 Changed Attached Namespace List 說明是哪幾個。</p>
<h3>容易搞混</h3><p>收到事件只表示「有東西變了」。改成什麼，要重新 Identify 才知道。</p>
<p class="qv-source">答案來自：Base 2.4 Figure 155（186 頁）、§5.2.13.1.5（226 頁）、§8.1.17（660 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（229 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-051">看詳細版的圖表和解說</a></p>
</article>
<article class="qv-question" id="q-052" data-question="52" data-merged=""><h2><span class="qv-number">Q52</span>更新韌體或重設之後，哪些 Identify 資料會改變？</h2>
<h3>答案</h3><p>新韌體成功啟用之後，FR 會變成新的版本，支援的功能和上限也可能跟著改變。單純重設或重新上電，這些能力通常不會變。</p>
<h3>原因</h3><p>能力是由韌體實作的，所以換了韌體，就應該把 Identify、CAP 和各種支援清單重新讀一次。</p>
<h3>容易搞混</h3><p>namespace 的識別碼不會因為重設改變。它從建立到刪除都固定。</p>
<p class="qv-source">答案來自：Base 2.4 <a href="/nvme/figure-reference/identify/zh-tw/#figure-b338">Figure 338</a>（340 頁）、<a href="/nvme/figure-reference/logs/zh-tw/#figure-b217">Figure 217</a>（229 頁）、§3.11（135–137 頁）、§3.11.1（137–138 頁）、§5.2.14.2.3（387 頁）</p>
<p class="qv-more"><a href="/DOCS/nvme-question-bank/identify.html#q-052">看詳細版的圖表和解說</a></p>
</article>
</main></div>
<script>
(function(){
 const id=location.hash.slice(1),old=/^(q-\d{3})-a-\d{2}$/.exec(id);
 if(old&&!document.getElementById(id))location.replace('#'+old[1]);
 const toggle=document.querySelector('[data-theme-toggle]'),root=document.documentElement;
 if(toggle)toggle.addEventListener('click',()=>{const dark=root.dataset.theme?root.dataset.theme==='dark':matchMedia('(prefers-color-scheme: dark)').matches;root.dataset.theme=dark?'light':'dark';});
 const input=document.getElementById('qa-search');if(!input)return;
 const list=document.getElementById('qa-results'),browse=document.getElementById('qa-browse'),count=document.getElementById('qa-count');
 const items=[...list.children].map(el=>[el,el.textContent.toLowerCase()]);
 input.closest('.qa-controls').hidden=false;
 function search(){
  const words=input.value.trim().toLowerCase().split(/\s+/).filter(Boolean);let found=0;
  items.forEach(([el,text])=>{const hit=words.every(word=>text.includes(word));el.hidden=!hit;found+=hit;});
  list.hidden=!words.length;browse.hidden=!!words.length;count.textContent=words.length?found+' / '+items.length:'';
 }
 input.addEventListener('input',search);search();
})();
</script>
