---
permalink: /nvme/boot-partitions-zh-tw/
detail: /DOCS/nvme-spec-report/base-boot-partitions/tutorial-zh-tw.html
layout: post
read_time: true
show_date: true
title: "NVMe Base 2.4：Boot Partitions：讀取、更新與寫入保護"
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
[English]({% post_url 2026-09-11-nvme-base-boot-partitions-en %})


<div class="nvme-note">
<section id="topic-overview" class="topic-overview">
<p class="reader-paragraph opening"><span class="paragraph-number" aria-label="00.01">00.01.</span><span class="paragraph-text">電腦剛通電時，只有主機裡固定的一小段程式在跑。它得先拿到真正的開機程式（例如 UEFI），可是這時作業系統還沒載入，和 SSD 之間連命令佇列都還沒建好。一種做法是把開機程式放在另一顆小晶片（例如 SPI flash）裡。NVMe 提供另一種：SSD 自己留兩塊一樣大的空間專門放它，叫 Boot Partition，這裡叫它開機分割區。主機不必先啟用控制器，就能把裡面的內容讀出來。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>NVMe</dt><dd>Non-Volatile Memory Express。主機和 SSD 溝通用的標準。</dd></div></dl>
<h2 id="main-ideas">這篇講三件事</h2>
<div class="topic-map">
<article><span class="axis-number">01</span><h3>讀出開機程式</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="01-01">01-01</span><span class="paragraph-text">主機說要哪一塊、哪一段、放到記憶體哪裡；控制器把資料搬過去，再回報有沒有成功。</span></p></article>
<article><span class="axis-number">02</span><h3>更新，再改用新的</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="02-01">02-01</span><span class="paragraph-text">傳過去不等於寫進去，寫進去也不等於已經改用它。這是三個動作，要分開確認。</span></p></article>
<article><span class="axis-number">03</span><h3>平時鎖住</h3><p class="axis-paragraph"><span class="axis-paragraph-number" aria-label="03-01">03-01</span><span class="paragraph-text">鎖住時只能讀，不能改。解開之後什麼時候會自己鎖回去，要看是誰在管這個鎖。</span></p></article>
</div>
<div class="overview-connections"><h3>為什麼要留兩塊</h3>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="00.02">00.02.</span><span class="paragraph-text">有兩塊，更新時就可以只動沒在用的那一塊，核對過再改用它；萬一寫壞了，原本那一塊還在。圖 1 就是這個過程：使用中的是 0 號，新版寫進 1 號，核對過才改用 1 號。</span></p>
<figure><div class="diagram-scroll"><svg class="v-narrow" viewBox="0 0 420 414" role="img"><title>更新的六個步驟，做完每一步，兩塊各是什麼樣子</title><desc>圖 1　更新的六個步驟，做完每一步，兩塊各是什麼樣子。粗綠框是那一步改變的地方；傳過去（①）和讀回核對（④）都不會改變任何一塊。</desc><text x="176" y="20" text-anchor="middle" font-size="16" font-weight="700">0 號</text><text x="336" y="20" text-anchor="middle" font-size="16" font-weight="700">1 號</text><text x="2" y="63" text-anchor="start" font-size="16" font-weight="700">開始</text><rect x="100" y="34" width="152" height="46" rx="6" class="v-command"/><text x="176" y="55" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><text x="176" y="72" text-anchor="middle" font-size="13" font-weight="700">使用中</text><rect x="260" y="34" width="152" height="46" rx="6" class="v-command"/><text x="336" y="63" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><text x="2" y="117" text-anchor="start" font-size="16" font-weight="700">① 傳過去</text><rect x="100" y="88" width="152" height="46" rx="6" class="v-command"/><text x="176" y="109" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><text x="176" y="126" text-anchor="middle" font-size="13" font-weight="700">使用中</text><rect x="260" y="88" width="152" height="46" rx="6" class="v-command"/><text x="336" y="117" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><text x="2" y="171" text-anchor="start" font-size="16" font-weight="700">② 解鎖</text><rect x="100" y="142" width="152" height="46" rx="6" class="v-command"/><text x="176" y="163" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><text x="176" y="180" text-anchor="middle" font-size="13" font-weight="700">使用中</text><rect x="260" y="142" width="152" height="46" rx="6" class="v-success v-changed"/><text x="336" y="171" text-anchor="middle" font-size="16" font-weight="400">舊版，已解鎖</text><text x="2" y="225" text-anchor="start" font-size="16" font-weight="700">③ 寫進去</text><rect x="100" y="196" width="152" height="46" rx="6" class="v-command"/><text x="176" y="217" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><text x="176" y="234" text-anchor="middle" font-size="13" font-weight="700">使用中</text><rect x="260" y="196" width="152" height="46" rx="6" class="v-success v-changed"/><text x="336" y="225" text-anchor="middle" font-size="16" font-weight="400">新版，已解鎖</text><text x="2" y="279" text-anchor="start" font-size="16" font-weight="700">④ 讀回核對</text><rect x="100" y="250" width="152" height="46" rx="6" class="v-command"/><text x="176" y="271" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><text x="176" y="288" text-anchor="middle" font-size="13" font-weight="700">使用中</text><rect x="260" y="250" width="152" height="46" rx="6" class="v-command"/><text x="336" y="279" text-anchor="middle" font-size="16" font-weight="400">新版，已解鎖</text><text x="2" y="333" text-anchor="start" font-size="16" font-weight="700">⑤ 改用它</text><rect x="100" y="304" width="152" height="46" rx="6" class="v-success v-changed"/><text x="176" y="333" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><rect x="260" y="304" width="152" height="46" rx="6" class="v-success v-changed"/><text x="336" y="325" text-anchor="middle" font-size="16" font-weight="400">新版，已解鎖</text><text x="336" y="342" text-anchor="middle" font-size="13" font-weight="700">使用中</text><text x="2" y="387" text-anchor="start" font-size="16" font-weight="700">⑥ 上鎖</text><rect x="100" y="358" width="152" height="46" rx="6" class="v-command"/><text x="176" y="387" text-anchor="middle" font-size="16" font-weight="400">舊版，鎖著</text><rect x="260" y="358" width="152" height="46" rx="6" class="v-success v-changed"/><text x="336" y="379" text-anchor="middle" font-size="16" font-weight="400">新版，鎖著</text><text x="336" y="396" text-anchor="middle" font-size="13" font-weight="700">使用中</text></svg></div><figcaption>圖 1　更新的六個步驟，做完每一步，兩塊各是什麼樣子。粗綠框是那一步改變的地方；傳過去（①）和讀回核對（④）都不會改變任何一塊。</figcaption></figure>
</div>
</section>
<section class="lesson" id="module-boot-read"><h2 id="heading-boot-read"><span class="section-number">01</span> 讀出開機程式的兩條路</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.01">01.01.</span><span class="paragraph-text">兩條路讀到的內容一樣，差在什麼時候能用。剛通電、什麼都還沒設定時，主機直接讀寫控制器的暫存器就能要資料。控制器啟用、能接受管理命令之後，也可以用 Get Log Page 命令，把同一份內容當成一份紀錄讀出來。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Get Log Page</dt><dd>讀紀錄的命令，用編號說明要哪一份。</dd></div></dl>
<!-- claim:BASEBOOT-BOOT-MODEL -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="01.02">01.02.</span><span class="paragraph-text">開機分割區是選用功能。支援它的控制器有兩塊，一樣大，編號 0 和 1。主機不必建立佇列，也不必啟用控制器，直接讀寫控制器的暫存器（規格叫 property）就能取得內容。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.3</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.3, 文件頁 586, PDF 頁 612</p></details>
<div class="table-wrap"><table><caption>兩條路差在哪裡</caption><thead><tr><th scope="col">比較什麼</th><th scope="col">直接讀寫暫存器</th><th scope="col">用 Get Log Page 命令</th></tr></thead><tbody><tr><td>什麼時候能用</td><td>通電就能用，控制器不必先啟用</td><td>控制器啟用，而且支援這份紀錄</td></tr><tr><td>讀到什麼</td><td>指定的那一段內容</td><td>前面多一小段表頭，後面才是內容</td></tr><tr><td>怎麼知道讀完了</td><td>看讀取狀態：進行中、成功或錯誤</td><td>看這筆命令的完成回報</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="01.03">01.03.</span><span class="paragraph-text">使用中的是 0 號，主機照樣可以讀 1 號，例如剛把新版寫進 1 號，想讀回來核對。讀 1 號不會讓 1 號變成使用中的那一塊；要改用它，得另外下命令。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>有沒有開機分割區</td><td>CAP（Controller Capabilities）.BPS（Boot Partition Support）</td><td>Boot Partition Support</td></tr><tr><td>使用中的是哪一塊</td><td>BPINFO（Boot Partition Information）.ABPID（Active Boot Partition ID）</td><td>Active Boot Partition ID</td></tr><tr><td>每一塊多大</td><td>BPINFO（Boot Partition Information）.BPSZ（Boot Partition Size）</td><td>Boot Partition Size，以 128 KiB 為單位</td></tr><tr><td>讀取狀態</td><td>BPINFO（Boot Partition Information）.BRS（Boot Read Status）</td><td>Boot Read Status：00b 沒有要求、01b 進行中、10b 成功、11b 錯誤</td></tr><tr><td>要讀哪一塊、從哪裡開始、讀多長</td><td>BPRSEL（Boot Partition Read Select）的 BPID（Boot Partition Identifier）、BPROF（Boot Partition Read Offset）、BPRSZ（Boot Partition Read Size）</td><td>Boot Partition Read Select；起點和長度以 4 KiB 為單位</td></tr><tr><td>放到主機記憶體的哪裡</td><td>BPMBL（Boot Partition Memory Buffer Location）.BMBBA（Boot Partition Memory Buffer Base Address）</td><td>Boot Partition Memory Buffer Base Address</td></tr><tr><td>開機分割區的那一份紀錄</td><td>LID（Log Page Identifier）15h</td><td>LID 是 Log Page Identifier，紀錄的編號</td></tr></tbody></table></div>
</section>
<section class="lesson" id="module-boot-protection"><h2 id="heading-boot-protection"><span class="section-number">02</span> 更新開機程式，平時把它鎖住</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.01">02.01.</span><span class="paragraph-text">更新時容易把四件事混在一起：新版傳給控制器了沒有、寫進分割區了沒有、改用它了沒有、鎖上了沒有。四件事各自要下命令，做完一件，不代表其他幾件也做了。鎖可以由兩種東西來管：Set Features，也就是改控制器設定的命令；或是 RPMB，SSD 裡一小塊要用金鑰證明身分才能改的儲存區。</span></p><dl class="term-note" aria-label="本段名詞"><div><dt>Set Features</dt><dd>改控制器設定的命令。</dd></div><div><dt>RPMB</dt><dd>Replay Protected Memory Block。需要金鑰才能寫入的一小塊安全空間。</dd></div></dl>
<!-- claim:BASEBOOT-BOOT-UPDATE -->
<p class="reader-paragraph"><span class="paragraph-number" aria-label="02.02">02.02.</span><span class="paragraph-text">更新的順序是：用 Firmware Image Download 命令把新版從頭依序傳給控制器；把要改的那一塊解鎖；用 Firmware Commit 命令寫進去；可以讀回來核對；再用一次 Firmware Commit 改用這一塊；最後鎖上。寫入時若遇到內部錯誤、重設或斷電，那一塊裡可能是舊的、新的，或新舊混在一起，所以規格建議先核對內容，再改用它。</span></p><details class="source-note"><summary>來源：Base 2.4 §8.1.3.2</summary><p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.3.2, 文件頁 587-588, PDF 頁 613-614</p></details>
<div class="table-wrap"><table><caption>重設或斷電之後，鎖會變成什麼樣子</caption><thead><tr><th scope="col">誰在管、現在的狀態</th><th scope="col">只重設控制器之後</th><th scope="col">斷電再上電之後</th></tr></thead><tbody><tr><td>Set Features 管，已解鎖</td><td>還是解鎖</td><td>鎖回去</td></tr><tr><td>Set Features 管，鎖到斷電</td><td>還是鎖著，命令也解不開</td><td>變成一般的已上鎖，要寫入得再解鎖</td></tr><tr><td>RPMB 管，已解鎖</td><td>鎖回去</td><td>鎖回去</td></tr></tbody></table></div>
<aside class="worked-example"><h3>舉個例子</h3><p class="reader-paragraph"><span class="paragraph-number" aria-label="02.03">02.03.</span><span class="paragraph-text">0 號正在用，主機只想更新 1 號。它可以只解開 1 號，0 號填「不改變」，原本的鎖就不受影響。之後查詢 0 號，看到的是它真正的狀態，不會是「不改變」。</span></p></aside>
<div class="table-wrap"><table><caption>關鍵字整理：規格裡的英文和縮寫</caption><thead><tr><th scope="col">這裡的說法</th><th scope="col">英文和縮寫</th><th scope="col">補充</th></tr></thead><tbody><tr><td>傳過去</td><td>Firmware Image Download</td><td>命令</td></tr><tr><td>寫進去</td><td>Firmware Commit，CA=110b</td><td>CA 是 Commit Action，選擇這個命令要做哪一種動作</td></tr><tr><td>改用它</td><td>Firmware Commit，CA=111b</td><td>更新 BPINFO.ABPID</td></tr><tr><td>設定鎖、查詢鎖</td><td>Set Features、Get Features，FID（Feature Identifier）85h</td><td>FID 是 Feature Identifier，功能的編號</td></tr><tr><td>兩塊各自的鎖</td><td>BP0WPS（Boot Partition 0 Write Protection State）、BP1WPS（Boot Partition 1 Write Protection State）</td><td>000b 不改變、001b 已解鎖、010b 已上鎖、011b 鎖到斷電、100b 由 RPMB 控制</td></tr><tr><td>已解鎖、已上鎖、鎖到斷電</td><td>Write Unlocked、Write Locked、Write Locked Until Power Cycle</td><td>狀態名稱</td></tr><tr><td>只重設控制器、斷電再上電</td><td>Controller Level Reset、power cycle</td><td>兩種事件</td></tr><tr><td>支援哪一種鎖的管法</td><td>BPCAP（Boot Partition Capabilities）</td><td>Boot Partition Capabilities，在 Identify Controller 資料裡</td></tr></tbody></table></div>
</section>
<section id="spec-reading"><h2>想看規格原文，從哪裡找</h2>
<p class="reader-paragraph"><span class="paragraph-number" aria-label="03.01">03.01.</span><span class="paragraph-text">照這張表找章節。中文詳細版另外逐張解釋了規格裡的圖表。</span></p>
<div class="table-wrap"><table><thead><tr><th scope="col">要說明的觀念</th><th scope="col">Spec 閱讀位置</th></tr></thead><tbody><tr><td>讀出開機程式的兩條路</td><td>Base 2.4 §8.1.3 · Base 2.4 §8.1.3.1 · Base 2.4 §5.2.13.1.21</td></tr><tr><td>更新開機程式，平時把它鎖住</td><td>Base 2.4 §8.1.3.2 · Base 2.4 §8.1.3.3 · Base 2.4 §5.2.30.1.39 · Base 2.4 §8.1.3.3.1-8.1.3.3.3 · Base 2.4 §5.2.30.1.39; 8.1.3.3.3</td></tr></tbody></table></div>
<a class="reading-link" href="/DOCS/nvme-spec-report/base-boot-partitions/tutorial-zh-tw.html">開啟完整中文教學與逐圖解釋 →</a></section>
<section id="knowledge-check"><h2 id="review-questions">學完後想一想</h2>
<!-- qa:base-boot-partitions-1 -->
<details class="review-question" id="qa-base-boot-partitions-1"><summary>1. 新版已經寫進 1 號了，開機分割區就改用 1 號了嗎？</summary>
<div data-qa-answer="base-boot-partitions-1"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="04.01">04.01.</span><span class="paragraph-text">還沒有。寫入和改用是兩個動作，要下兩次 Firmware Commit 命令。分開的好處是中間可以先把 1 號讀回來核對，確定沒問題才改用它。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.3.2, 文件頁 587-588, PDF 頁 613-614</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.3, 文件頁 586, PDF 頁 612</p>
</details></details>
<!-- qa:base-boot-partitions-2 -->
<details class="review-question" id="qa-base-boot-partitions-2"><summary>2. 把 1 號解鎖之後，只重設控制器、沒有斷電，它會自己鎖回去嗎？</summary>
<div data-qa-answer="base-boot-partitions-2"><p class="reader-paragraph review-answer"><span class="paragraph-number" aria-label="04.02">04.02.</span><span class="paragraph-text">看是誰在管。由 Set Features 管時不會，要斷電再上電才會鎖回去。由 RPMB 管時會，重設和斷電都會。</span></p></div>
<details class="source-note"><summary>來源</summary>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §5.2.30.1.39, 文件頁 513-514, PDF 頁 539-540</p>
<p>來源：NVME-BASE-2.4, Rev. 2.4, §8.1.3.3.1-8.1.3.3.3, 文件頁 589-594, PDF 頁 615-620</p>
</details></details>
</section>
<footer class="reference-editions"><details class="source-note"><summary>採用的規格版本</summary><p>NVM Express Base Specification, Revision 2.4</p></details></footer>
</div>
