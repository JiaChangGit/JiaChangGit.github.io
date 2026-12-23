---
permalink: /nvme/sanitize-zh-tw/
detail: /DOCS/nvme-spec-report/base-sanitize/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：Sanitize：清除範圍、方法與完成判斷"
date: 2026-09-11
description: "從主題主軸到關鍵機制、條件與例子的 NVMe 技術報告。"
lang: zh-Hant-TW
img: posts/2026/dogMC_title.jpg
tags: [NVMe, PCIe, Specification]
category: NVMe
author: Jia-Chang
github: JiaChangGit/JiaChangGit.github.io/tree/main/DOCS/nvme-spec-report
toc: yes
nvme_notes: true
---
[English]({% post_url 2026-09-11-nvme-base-sanitize-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">公司汰換一批 SSD，準備轉賣。刪掉檔案不夠：SSD 會把資料搬來搬去，舊的那一份可能還留在別的地方，主機看不到，拆開晶片卻讀得出來。Sanitize 就是請裝置自己動手，把所有可能藏著使用者資料的地方都處理掉，讓舊資料再也找不回來。</span></p>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>清哪裡、怎麼清</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">可以清整顆裝置，也可以只清一個 namespace（一塊格式化好的儲存空間）。方法有三種：直接抹除、換掉加密金鑰、覆寫。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>namespace</dt><dd>一塊格式化好的儲存空間，每塊有編號；在作業系統裡通常顯示成一顆磁碟。</dd></div></dl></article>
<article><span class="axis-number">02</span><h3>命令成功只代表開始了</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">清除在背景進行，可能要很久，中途斷電也會接著做。有沒有做完、有沒有成功，要看狀態紀錄。</span></p></article>
<article><span class="axis-number">03</span><h3>可以先檢查再放行</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">有的裝置讓主機在清除後先讀讀看，確認真的清掉了，再把空間釋放。</span></p></article>
</div>
<div class="overview-connections"><h3>一次清除的過程</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">圖 1 是整個過程。主機①選好方法送出命令，裝置很快就回報成功，但這時清除才剛開始。裝置②在背景慢慢做，主機偶爾看一下進度就好，看得太勤反而拖慢它。如果一開始有要求，清完之後會停在③，讓主機讀讀看；主機說檢查完了，裝置才④把空間釋放。最後⑤一定要看狀態紀錄，確認結果是成功。</span></p>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.03">00.03.</span><span class="paragraph-text">清除一旦開始就停不下來。重開機、斷電再上電，它都會接著做到有結果為止。所以送出命令之前，要先確定選對了對象。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 460" role="img"><title>一次清除從送出命令到完成</title><desc>圖 1　一次清除從送出命令到完成。虛線是選了「先讓我檢查」才會走的路。①的命令成功，只代表清除開始了；要到⑤才是做完。</desc><rect x="60" y="10" width="300" height="58" rx="6" class="v-command"/><text x="210" y="35" text-anchor="middle" font-size="15" font-weight="700">① 選方法，送出命令</text><text x="210" y="56" text-anchor="middle" font-size="13" font-weight="400">裝置回報：開始了</text><path d="M210,68 L210,98" class="v-line"/><path d="M205,91 L210,98 L215,91" class="v-line"/><rect x="60" y="98" width="300" height="58" rx="6" class="v-object"/><text x="210" y="123" text-anchor="middle" font-size="15" font-weight="700">② 在背景清除</text><text x="210" y="144" text-anchor="middle" font-size="13" font-weight="400">可能很久，斷電後會接著做</text><path d="M110,156 L110,200" class="v-line" stroke-dasharray="5 4"/><path d="M105,193 L110,200 L115,193" class="v-line"/><text x="118" y="184" text-anchor="start" font-size="13" font-weight="400">要先檢查</text><rect x="6" y="200" width="208" height="58" rx="6" class="v-decision"/><text x="110" y="225" text-anchor="middle" font-size="15" font-weight="700">③ 主機讀來檢查</text><text x="110" y="246" text-anchor="middle" font-size="13" font-weight="400">不一定有這一步</text><path d="M110,258 L110,300" class="v-line" stroke-dasharray="5 4"/><path d="M105,293 L110,300 L115,293" class="v-line"/><text x="118" y="284" text-anchor="start" font-size="13" font-weight="400">檢查完了</text><rect x="6" y="300" width="208" height="46" rx="6" class="v-object"/><text x="110" y="329" text-anchor="middle" font-size="15" font-weight="700">④ 把空間全部釋放</text><path d="M110,346 L110,390" class="v-line" stroke-dasharray="5 4"/><path d="M105,383 L110,390 L115,383" class="v-line"/><path d="M310,156 L310,390" class="v-line"/><path d="M305,383 L310,390 L315,383" class="v-line"/><text x="302" y="280" text-anchor="end" font-size="13" font-weight="400">不檢查</text><rect x="6" y="390" width="408" height="58" rx="6" class="v-success"/><text x="210" y="415" text-anchor="middle" font-size="15" font-weight="700">⑤ 看狀態紀錄，確認成功或失敗</text><text x="210" y="436" text-anchor="middle" font-size="13" font-weight="400">失敗就不能當成已經清乾淨</text></svg></div><figcaption>圖 1　一次清除從送出命令到完成。虛線是選了「先讓我檢查」才會走的路。①的命令成功，只代表清除開始了；要到⑤才是做完。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-sanitize-scope"><h2 id="heading-sanitize-scope"><span class="section-number">01</span> 清除會處理哪些地方</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">清除的對象是「可能留有使用者資料的地方」，不是裝置裡的所有東西。韌體、開機分割區這些不放使用者資料的地方，清除之後還在。</span></p>
<!-- claim:BASESANITIZE-SAN-SCOPE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">清除整顆裝置和清除一個 namespace，處理的範圍不同。每個 namespace 都清過一遍，不等於清過整顆，「整顆已清除」（GDE）也不會因此變成 1。兩種清除都不影響開機分割區和 RPMB；紀錄和設定裡如果有使用者資料，就會在必要時修改。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>RPMB</dt><dd>Replay Protected Memory Block。需要金鑰才能寫入的一小塊安全空間。</dd></div><div><dt>GDE</dt><dd>Global Data Erased。整顆裝置清除之後，還沒有寫入過新資料。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §8.1.27</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.27, 文件頁 711-712, PDF 頁 737-738</p></details>
<div class="table-wrap"><table><caption>兩種清除範圍的差別</caption><thead><tr><th scope="col">地方</th><th scope="col">清除整顆裝置</th><th scope="col">只清除一個 namespace</th></tr></thead><tbody><tr><td>存使用者資料的媒體，包括已刪掉的部分</td><td>全部處理</td><td>只處理它用過的部分</td></tr><tr><td>快取、內部緩衝區</td><td>有使用者資料的都處理</td><td>和它有關的才處理</td></tr><tr><td>設定值、紀錄</td><td>必要時修改，避免從那裡找回資料</td><td>同左，只看和它有關的資料</td></tr><tr><td>控制器裡的記憶體</td><td>資料會處理；佇列看裝置怎麼做</td><td>不動</td></tr><tr><td>韌體、開機分割區、借用的主機記憶體</td><td>不動</td><td>不動</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">裝置上有三個 namespace，一個一個都清除完了。這不等於整顆裝置都清過：控制器裡的記憶體沒有處理，「整顆已清除」的記號也不會亮。要轉賣整顆，就用清除整顆的命令。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>清除整顆裝置</td><td>NVM（Non-Volatile Memory）subsystem sanitize operation</td><td>用 Sanitize 命令</td></tr><tr><td>清除一個 namespace</td><td>namespace sanitize operation</td><td>用 Sanitize Namespace 命令</td></tr><tr><td>整顆已清除、這個 namespace 已清除</td><td>GDE（Global Data Erased）、NDE（Namespace Data Erased）</td><td>清完之後再寫入就會熄掉</td></tr><tr><td>控制器裡的記憶體</td><td>Controller Memory Buffer（CMB）</td><td>可以放佇列和資料</td></tr><tr><td>借用的主機記憶體</td><td>Host Memory Buffer（HMB）</td><td>由主機自己處理</td></tr><tr><td>斷電還在的記憶體</td><td>Persistent Memory Region（PMR）</td><td>清整顆之前要先關掉</td></tr><tr><td>上鎖用的安全儲存區</td><td>Replay Protected Memory Block（RPMB）</td><td>不放一般使用者資料</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sanitize-command"><h2 id="heading-sanitize-command"><span class="section-number">02</span> 三種方法，還有幾個選項</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">先問裝置支援哪些方法，再選一種。除了方法，還可以決定失敗了能不能放棄、清完要不要先檢查、空間要不要釋放。有些組合不能一起選。</span></p>
<!-- claim:BASESANITIZE-SAN-COMMAND -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">清整顆的命令，選項都放在 CDW10：方法或動作（SANACT，位元 2:0）、失敗後能不能放棄（AUSE，3）、覆寫次數（OWPASS，7:4）、每次反相（OIPBP，8）、不釋放空間（NDAS，9）、先檢查（EMVS，10）、一定要達到高標準（PREQ，11）；覆寫的內容在 CDW11。SANACT 的值：001b 放棄失敗、010b Block Erase、011b Overwrite、100b Crypto Erase、101b 結束檢查，其他保留。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>OWPASS</dt><dd>Overwrite Pass Count。覆寫幾次，填 0 代表 16 次。</dd></div><div><dt>SANACT</dt><dd>Sanitize Action。要用哪一種方法清除，或是要放棄失敗、結束檢查。</dd></div><div><dt>CDW10</dt><dd>Command Dword 10。命令的第 10 個欄位，每個欄位 4 bytes；從這裡開始，內容依命令而不同。</dd></div><div><dt>CDW11</dt><dd>Command Dword 11。命令的第 11 個欄位，內容依命令而不同。</dd></div><div><dt>OIPBP</dt><dd>Overwrite Invert Pattern Between Passes。每覆寫一次，內容要不要反相。</dd></div><div><dt>AUSE</dt><dd>Allow Unrestricted Sanitize Exit。失敗之後可不可以放棄：0 不可以（嚴格），1 可以（寬鬆）。</dd></div><div><dt>EMVS</dt><dd>Enter Media Verification State。清完之後先停下來，讓主機檢查。</dd></div><div><dt>NDAS</dt><dd>No-Deallocate After Sanitize。要求清完之後不要把空間標成沒有使用。</dd></div><div><dt>PREQ</dt><dd>Purge Required。一定要清到連實驗室都還原不了的程度。</dd></div><div><dt>CDW</dt><dd>CDW（Command Dword）；命令中的 32-bit 欄位單位，例如 CDW10 的 10 是欄位 index，不是 byte offset。</dd></div></dl><details class="source-note"><summary>來源：Base 2.4 §5.2.26</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.26, 文件頁 448-451, PDF 頁 474-477</p></details>
<div class="table-wrap"><table><caption>三種清除方法</caption><thead><tr><th scope="col">方法</th><th scope="col">怎麼做</th><th scope="col">要注意什麼</th></tr></thead><tbody><tr><td>抹除（Block Erase）</td><td>用媒體自己的抹除方式清掉</td><td>清完讀到什麼，由廠商決定</td></tr><tr><td>換金鑰（Crypto Erase）</td><td>資料原本就加密，把金鑰換掉就解不開</td><td>沒加密的部分要用別的方法清；舊金鑰不能留下副本</td></tr><tr><td>覆寫（Overwrite）</td><td>用固定的內容蓋過去，可以蓋很多次</td><td>會消耗快閃記憶體的壽命</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">要清掉一顆 SSD，還想自己抽查：選「抹除」，加上「先讓我檢查」。這時不能再要求「不要釋放空間」，兩個一起選，命令會被拒絕。覆寫也不能搭配檢查。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>選方法或動作</td><td>SANACT（Sanitize Action）</td><td>也用來放棄失敗、結束檢查</td></tr><tr><td>失敗後能不能放棄</td><td>AUSE（Allow Unrestricted Sanitize Exit）</td><td>0 是嚴格，1 是寬鬆</td></tr><tr><td>清完先讓我檢查</td><td>EMVS（Enter Media Verification State）</td><td>裝置用 VERS、NVERS 說它支不支援</td></tr><tr><td>不要釋放空間</td><td>NDAS（No-Deallocate After Sanitize）</td><td>裝置用 NDI 說它做不到</td></tr><tr><td>做不到時要拒絕還是照做</td><td>NODRM（No-Deallocate Response Mode）</td><td>在 Sanitize Config 設定裡</td></tr><tr><td>一定要達到高標準</td><td>PREQ（Purge Required）</td><td>裝置用 SPRRS 說它支不支援</td></tr><tr><td>覆寫的次數、內容、要不要反相</td><td>OWPASS（Overwrite Pass Count）、OVRPAT（Overwrite Pattern）、OIPBP（Overwrite Invert Pattern Between Passes）</td><td>次數填 0 代表 16 次</td></tr><tr><td>支援哪些方法</td><td>SANICAP（Sanitize Capabilities）</td><td>在 Identify Controller 裡</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sanitize-state"><h2 id="heading-sanitize-state"><span class="section-number">03</span> 做到哪裡了，失敗了怎麼辦</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">狀態紀錄會告訴你三件事：現在在哪一個階段、這個階段做了多少、上一次的結果。只看其中一個，很容易誤會。</span></p>
<!-- claim:BASESANITIZE-SAN-BACKGROUND -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.02">03.02.</span><span class="paragraph-text">清除在背景執行。開始之後，控制器先更新狀態紀錄（81h），再回報命令完成；之後的進度要看狀態紀錄和通知。執行中的清除不能中止，重設或斷電之後也會繼續；但「等主機檢查」這一段，可能因為某些重設而被取消。</span></p><details class="source-note"><summary>來源：Base 2.4 §5.2.26.1; 8.1.27.1</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.26.1; 8.1.27.1, 文件頁 451,712-713, PDF 頁 477,738-739</p></details>
<div class="table-wrap"><table><caption>狀態紀錄怎麼看</caption><thead><tr><th scope="col">看到什麼</th><th scope="col">代表什麼</th><th scope="col">接著可以做什麼</th></tr></thead><tbody><tr><td>還在清除</td><td>背景工作沒結束</td><td>過幾分鐘再看一次</td></tr><tr><td>等主機檢查</td><td>清除本身成功了，整件事還沒完</td><td>讀讀看，再說檢查完了</td></tr><tr><td>失敗（嚴格）</td><td>資料不能當成已清除</td><td>只能用嚴格方式重做</td></tr><tr><td>失敗（寬鬆）</td><td>資料不能當成已清除</td><td>重做，或者放棄</td></tr><tr><td>閒置</td><td>沒有在清除</td><td>要看上次的結果，才知道成不成功</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="03.03">03.03.</span><span class="paragraph-text">進度走到底了，狀態卻還是「進行中」：裝置在等主機檢查。主機說檢查完之後，進度又從 0 開始，因為釋放空間是另一個階段。這不是倒退。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>狀態紀錄</td><td>Sanitize Status log page，81h</td><td>斷電後還在</td></tr><tr><td>上一次的結果</td><td>SOS（Sanitize Operation Status）</td><td>沒做過、成功、進行中、失敗等</td></tr><tr><td>現在在哪一階段、在哪一階段失敗</td><td>SANS（Sanitize State）、FAILS（Failure State）</td><td>七種狀態</td></tr><tr><td>這一階段的進度</td><td>SPROG（Sanitize Progress）</td><td>換階段就重算</td></tr><tr><td>檢查被取消了</td><td>MVCNCLD（Media Verification Canceled）</td><td>某些重設會造成</td></tr><tr><td>清除中（嚴格、寬鬆）</td><td>Restricted Processing、Unrestricted Processing</td><td>開始時由命令決定</td></tr><tr><td>等主機檢查、釋放空間</td><td>Media Verification、Post-Verification Deallocation</td><td>要求先檢查才會有</td></tr><tr><td>放棄失敗</td><td>Exit Failure Mode</td><td>只有寬鬆的失敗可以</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-sanitize-read"><h2 id="heading-sanitize-read"><span class="section-number">04</span> 清除中不能做什麼，檢查時怎麼讀</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">清除期間，裝置只接受少數命令。等主機檢查時，讀取命令又可以用了，但規則和平常不同：就算資料的檢查碼已經壞掉，只要讀得出來，就會把內容交給你看。</span></p>
<!-- claim:BASESANITIZE-SAN-RESTRICT -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">清整顆期間，哪些管理命令和紀錄可以用，以 Figure 144 為準：Boot Partition 紀錄可以，Telemetry 的兩份（07h、08h）不行；不在清單裡的，回報 Sanitize In Progress。只清一個 namespace 時，改看 Figures 145、146，並依 namespace 判斷。等主機檢查時，讀取有特別的例外。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.27.5; 5.1.1-5.1.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.27.5; 5.1.1-5.1.2, 文件頁 178-181,730-732, PDF 頁 204-207,756-758</p></details>
<div class="table-wrap"><table><caption>檢查時讀到的各種回答</caption><thead><tr><th scope="col">檢查時的情況</th><th scope="col">裝置怎麼回答</th><th scope="col">代表什麼</th></tr></thead><tbody><tr><td>讀得出來</td><td>回傳實際內容，用一個專門的狀態碼</td><td>拿來和預期的結果比對</td></tr><tr><td>讀不出來</td><td>回報讀取錯誤</td><td>不會編一份假資料給你</td></tr><tr><td>要求比對保護資訊</td><td>命令被拒絕</td><td>檢查碼本來就可能壞了，不能要求比對</td></tr><tr><td>讀到已釋放的空間</td><td>照一般「沒有資料」的規則回答</td><td>看不出原本的媒體有沒有清</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="04.03">04.03.</span><span class="paragraph-text">清完之後讀到的不是零，不代表失敗。抹除之後讀到什麼由廠商決定，換金鑰之後是一堆沒有意義的內容，覆寫才會是你指定的內容。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>專門的狀態碼</td><td>Successful Media Verification Read</td><td>只在檢查那一站出現</td></tr><tr><td>要求比對保護資訊</td><td>PRCHK（Protection Information Check）、STC（Self-test Code）</td><td>檢查時兩個都要是 0</td></tr><tr><td>讀不出來</td><td>Unrecovered Read Error</td><td>媒體真的讀不到</td></tr><tr><td>清除中，拒絕命令</td><td>Sanitize In Progress</td><td>清整顆時的狀態碼</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="05.01">05.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>清除會處理哪些地方</td><td>Base 2.4 §8.1.27 · Base 2.4 §8.1.27.2-8.1.27.3 · NVM 1.3 §5.12</td></tr><tr><td>三種方法，還有幾個選項</td><td>Base 2.4 §5.2.26 · Base 2.4 §8.1.27.1; 5.2.27 · Base 2.4 §5.2.30.1.16; 8.1.27.2-8.1.27.3 · Base 2.4 §5.2.26; 8.1.27.1 · Base 2.4 §5.2.26; 8.1.27.3</td></tr><tr><td>做到哪裡了，失敗了怎麼辦</td><td>Base 2.4 §5.2.26.1; 8.1.27.1 · Base 2.4 §8.1.27.4 · Base 2.4 §8.1.27.4.6-8.1.27.4.7 · Base 2.4 §5.2.13.1.38 · Base 2.4 §5.2.13.1.38; 8.1.27.3 · Base 2.4 §8.1.27.1; 8.1.27.4</td></tr><tr><td>清除中不能做什麼，檢查時怎麼讀</td><td>Base 2.4 §8.1.27.5; 5.1.1-5.1.2 · Base 2.4 §8.1.27.5 · NVM 1.3 §4.1.7; 5.12 · NVM 1.3 §5.12 · NVM 1.3 §5.12.1</td></tr></tbody></table></div><dl class="term-note" aria-label="本段名詞"><div><dt>NVM</dt><dd>Non-Volatile Memory。斷電後內容還在的儲存媒體，例如快閃記憶體。</dd></div></dl>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-sanitize/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-sanitize-1 -->
<details class="review-question" id="qa-base-sanitize-1"><summary>1. 清除命令回報成功，可以馬上把 SSD 拆下來轉賣嗎？</summary>
<div data-qa-answer="base-sanitize-1"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.01">06.01.</span><span class="paragraph-text">還不行。命令成功只代表清除開始了，背景工作可能還要很久。要等狀態紀錄說這一次的結果是成功。進度和預估時間只是參考。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.26.1; 8.1.27.1, 文件頁 451,712-713, PDF 頁 477,738-739</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.38, 文件頁 313-319, PDF 頁 339-345</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.13.1.38; 8.1.27.3, 文件頁 314-319,718, PDF 頁 340-345,744</p>
</details></details>
<!-- qa:base-sanitize-2 -->
<details class="review-question" id="qa-base-sanitize-2"><summary>2. 清完之後讀到的不是全部都是零，是不是沒清乾淨？</summary>
<div data-qa-answer="base-sanitize-2"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="06.02">06.02.</span><span class="paragraph-text">不一定。抹除之後的內容由廠商決定，換金鑰之後是沒有意義的內容，覆寫才是你指定的。空間釋放之後，讀到的又是另一套規則。成不成功要看狀態紀錄。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.27.2-8.1.27.3, 文件頁 714-717, PDF 頁 740-743</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §5.12, 文件頁 174, PDF 頁 174</p>
<p>來源：NVME-NVM-CS-1.3, Rev. 1.3, §5.12.1, 文件頁 174-175, PDF 頁 174-175</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p><p>NVM Express NVM Command Set Specification, Revision 1.3</p></details></footer>
</div>
